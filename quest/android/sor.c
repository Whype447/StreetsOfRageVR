/* The app's own library: starts Python on a thread of its own, plays the sound, passes on gamepad buttons and requests to Java. */
#include <aaudio/AAudio.h>
#include <android/log.h>
#include <jni.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>
#include <Python.h>
#define API __attribute__((visibility("default")))
#define LOG(...) __android_log_print(ANDROID_LOG_INFO, "StreetsOfRageVR", __VA_ARGS__)

static JavaVM *vm; static jobject activity; static atomic_int leaving; static char app[512];
static __thread JNIEnv *env;

API void *sor_vm(void) { return vm; }
API void *sor_activity(void) { return activity; }
API int sor_leaving(void) { return atomic_load(&leaving); }
API void sor_log(const char *s) { LOG("%s", s); }

static JNIEnv *here(void) { if (!env) (*vm)->AttachCurrentThread(vm, &env, NULL); return env; }
static void ask(const char *what, const char *text) {
    JNIEnv *e = here(); jclass c = (*e)->GetObjectClass(e, activity); jmethodID m = (*e)->GetMethodID(e, c, what, "(Ljava/lang/String;)V");
    jstring s = (*e)->NewStringUTF(e, text); (*e)->CallVoidMethod(e, activity, m, s);
    if ((*e)->ExceptionCheck(e)) { (*e)->ExceptionDescribe(e); (*e)->ExceptionClear(e); }
    (*e)->DeleteLocalRef(e, s); (*e)->DeleteLocalRef(e, c);
}
API void sor_pick(void) { ask("pick", ""); }
API void sor_problem(const char *text) { ask("problem", text); }

/* ---- sound: 44.1 kHz stereo, a ring between the game and the headset's audio thread */
#define FRAMES 16384u                                    /* a power of two */
#define MOST 6615u                                       /* never more than 150 ms behind */
static int32_t ring[FRAMES]; static atomic_uint head, tail; static AAudioStream *stream; static atomic_int broken; static int waiting = 1;

static aaudio_data_callback_result_t more(AAudioStream *s, void *u, void *out, int32_t n) {
    int32_t *o = out; unsigned t = atomic_load(&tail), have = atomic_load(&head) - t;
    if (have > FRAMES) have = 0;
    if (waiting && have < 1470) { memset(o, 0, n * 4); return AAUDIO_CALLBACK_RESULT_CONTINUE; }     /* start again with 33 ms in hand */
    waiting = 0;
    if (have > MOST) { t += have - 2205; have = 2205; }
    for (int32_t i = 0; i < n; i++) o[i] = (unsigned)i < have ? ring[(t + i) & (FRAMES - 1)] : 0;
    if ((unsigned)n > have) { waiting = 1; t += have; } else t += n;
    atomic_store(&tail, t); return AAUDIO_CALLBACK_RESULT_CONTINUE;
}
static void lost(AAudioStream *s, void *u, aaudio_result_t e) { atomic_store(&broken, 1); }
static void open_sound(void) {
    AAudioStreamBuilder *b; if (AAudio_createStreamBuilder(&b) != AAUDIO_OK) return;
    AAudioStreamBuilder_setFormat(b, AAUDIO_FORMAT_PCM_I16); AAudioStreamBuilder_setChannelCount(b, 2); AAudioStreamBuilder_setSampleRate(b, 44100);
    AAudioStreamBuilder_setPerformanceMode(b, AAUDIO_PERFORMANCE_MODE_LOW_LATENCY); AAudioStreamBuilder_setUsage(b, AAUDIO_USAGE_GAME);
    AAudioStreamBuilder_setDataCallback(b, more, NULL); AAudioStreamBuilder_setErrorCallback(b, lost, NULL);
    aaudio_result_t r = AAudioStreamBuilder_openStream(b, &stream); AAudioStreamBuilder_delete(b);
    if (r == AAUDIO_OK) r = AAudioStream_requestStart(stream); else stream = NULL;
    LOG("sound: %s", AAudio_convertResultToText(r));
}
API void sor_sound(const void *data, int bytes) {
    static int tried;
    if (atomic_exchange(&broken, 0) && stream) { AAudioStream_close(stream); stream = NULL; tried = 0; }      /* headphones in or out */
    if (!stream) { if (tried++ % 300) return; open_sound(); if (!stream) return; }
    unsigned n = bytes / 4, h = atomic_load(&head), used = h - atomic_load(&tail); const int32_t *d = data;
    if (used + n > FRAMES) return;
    for (unsigned i = 0; i < n; i++) ring[(h + i) & (FRAMES - 1)] = d[i];
    atomic_store(&head, h + n);
}

/* ---- a gamepad, as Android reports it; the order is the one glfw.py uses */
static _Atomic float axes[6]; static atomic_int buttons[15], pad_there;
API int sor_gamepad(float *a, int32_t *b) {
    for (int i = 0; i < 6; i++) a[i] = atomic_load(&axes[i]);
    for (int i = 0; i < 15; i++) b[i] = atomic_load(&buttons[i]);
    return atomic_load(&pad_there);
}
API JNIEXPORT void JNICALL Java_fanmod_streetsofrage_vr_VrActivity_axis(JNIEnv *e, jclass c, jint i, jfloat v) { if (i >= 0 && i < 6) atomic_store(&axes[i], v); atomic_store(&pad_there, 1); }
API JNIEXPORT void JNICALL Java_fanmod_streetsofrage_vr_VrActivity_button(JNIEnv *e, jclass c, jint i, jint v) { if (i >= 0 && i < 15) atomic_store(&buttons[i], v); atomic_store(&pad_there, 1); }
API JNIEXPORT void JNICALL Java_fanmod_streetsofrage_vr_VrActivity_leave(JNIEnv *e, jclass c) { atomic_store(&leaving, 1); }

/* ---- Python */
static void add(PyConfig *c, const char *path) { char p[1024]; snprintf(p, sizeof p, "%s/%s", app, path); wchar_t *w = Py_DecodeLocale(p, NULL); PyWideStringList_Append(&c->module_search_paths, w); PyMem_RawFree(w); }
static void *run(void *unused) {
    here(); PyPreConfig pre; PyPreConfig_InitIsolatedConfig(&pre); pre.utf8_mode = 1; Py_PreInitialize(&pre);
    PyConfig c; PyConfig_InitIsolatedConfig(&c); c.write_bytecode = 0; c.site_import = 0; c.install_signal_handlers = 0; c.optimization_level = 0;
    char p[1024]; snprintf(p, sizeof p, "%s/python", app); PyConfig_SetBytesString(&c, &c.home, p);
    c.module_search_paths_set = 1; add(&c, "game"); add(&c, "python/lib"); add(&c, "python/lib-dynload"); add(&c, "site");
    snprintf(p, sizeof p, "%s/game/start.py", app); PyConfig_SetBytesString(&c, &c.run_filename, p);
    PyStatus s = Py_InitializeFromConfig(&c); PyConfig_Clear(&c);
    if (PyStatus_Exception(s)) { LOG("Python did not start: %s", s.err_msg ? s.err_msg : "?"); ask("problem", s.err_msg ? s.err_msg : "Python did not start"); return NULL; }
    int code = Py_RunMain(); LOG("the game ended (%d)", code);
    if (!code) ask("done", "");
    return NULL;
}
API JNIEXPORT void JNICALL Java_fanmod_streetsofrage_vr_VrActivity_start(JNIEnv *e, jobject self, jstring where, jstring home, jstring libs) {
    (*e)->GetJavaVM(e, &vm); activity = (*e)->NewGlobalRef(e, self); const char *t;
    t = (*e)->GetStringUTFChars(e, where, NULL); strncpy(app, t, sizeof app - 1); setenv("HOME", t, 1); setenv("TMPDIR", t, 1); (*e)->ReleaseStringUTFChars(e, where, t);
    t = (*e)->GetStringUTFChars(e, home, NULL); setenv("SOR_HOME", t, 1); (*e)->ReleaseStringUTFChars(e, home, t);
    t = (*e)->GetStringUTFChars(e, libs, NULL); setenv("SOR_LIBS", t, 1); (*e)->ReleaseStringUTFChars(e, libs, t);
    pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a, 16 << 20); pthread_attr_setdetachstate(&a, PTHREAD_CREATE_DETACHED); pthread_t th; pthread_create(&th, &a, run, NULL);
}
