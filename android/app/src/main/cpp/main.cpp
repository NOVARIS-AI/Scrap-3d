#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

#include "MobileGestureController.h"
#include "VulkanViewportProbe.h"

#include <atomic>
#include <cstdio>
#include <mutex>
#include <string>
#include <jni.h>

static bool SDLCALL handle_app_lifecycle(void *userdata, SDL_Event *event)
{
    auto *active = static_cast<std::atomic<bool> *>(userdata);
    if (event->type == SDL_EVENT_WILL_ENTER_BACKGROUND ||
        event->type == SDL_EVENT_DID_ENTER_BACKGROUND) {
        active->store(false);
    }
    else if (event->type == SDL_EVENT_WILL_ENTER_FOREGROUND ||
             event->type == SDL_EVENT_DID_ENTER_FOREGROUND) {
        active->store(true);
    }
    return true;
}

namespace {
std::mutex g_document_mutex;
std::string g_pending_document;
bool g_pending_document_is_save_destination = false;
std::atomic<bool> g_reset_gesture_requested{false};
}

extern "C" JNIEXPORT void JNICALL
Java_com_novaris_scrap3d_Scrap3DActivity_nativeOnDocumentSelected(
    JNIEnv *env, jclass, jstring value, jboolean save_destination)
{
    if (value == nullptr) {
        return;
    }
    const char *utf8 = env->GetStringUTFChars(value, nullptr);
    if (utf8 == nullptr) {
        return;
    }
    {
        std::lock_guard<std::mutex> lock(g_document_mutex);
        g_pending_document.assign(utf8);
        g_pending_document_is_save_destination = save_destination == JNI_TRUE;
    }
    env->ReleaseStringUTFChars(value, utf8);
}

extern "C" JNIEXPORT void JNICALL
Java_com_novaris_scrap3d_Scrap3DActivity_nativeResetGestureState(JNIEnv *, jclass)
{
    g_reset_gesture_requested.store(true);
}

int main(int, char **)
{
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_EVENTS)) {
        std::fprintf(stderr, "Scrap 3D: SDL_Init failed: %s\n", SDL_GetError());
        return 1;
    }

    // Load Vulkan after video initialization and before creating a Vulkan window.
    if (!SDL_Vulkan_LoadLibrary(nullptr)) {
        std::fprintf(stderr, "Scrap 3D: Vulkan loader unavailable: %s\n", SDL_GetError());
        SDL_Quit();
        return 2;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Scrap 3D Android Host",
        1280,
        720,
        SDL_WINDOW_RESIZABLE | SDL_WINDOW_VULKAN
    );

    if (window == nullptr) {
        std::fprintf(stderr, "Scrap 3D: Vulkan window creation failed: %s\n", SDL_GetError());
        SDL_Vulkan_UnloadLibrary();
        SDL_Quit();
        return 3;
    }

    scrap3d::mobile::VulkanViewportProbe vulkan;
    if (!vulkan.initialize(window)) {
        std::fprintf(stderr, "Scrap 3D: Vulkan surface/device/swapchain initialization failed.\n");
        vulkan.shutdown();
        SDL_DestroyWindow(window);
        SDL_Vulkan_UnloadLibrary();
        SDL_Quit();
        return 4;
    }

    std::atomic<bool> app_active{true};
    SDL_AddEventWatch(handle_app_lifecycle, &app_active);

    scrap3d::mobile::MobileGestureController gestures;
    scrap3d::mobile::ViewportGestureState view;
    bool was_active = true;
    bool running = true;
    while (running) {
        if (g_reset_gesture_requested.exchange(false)) {
            gestures.reset();
            view = {};
        }

        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_EVENT_QUIT ||
                (event.type == SDL_EVENT_KEY_DOWN && event.key.key == SDLK_ESCAPE)) {
                running = false;
            }
            if (event.type == SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED) {
                vulkan.recreate_swapchain();
            }
            gestures.handle(event, view);
        }

        std::string selected_document;
        bool selected_is_save_destination = false;
        {
            std::lock_guard<std::mutex> lock(g_document_mutex);
            selected_document.swap(g_pending_document);
            selected_is_save_destination = g_pending_document_is_save_destination;
        }
        if (!selected_document.empty()) {
            // The SAF adapter now returns a private cache path (open) or a
            // content:// destination (save). The Blender file reader/writer
            // consumes this hand-off once the engine library is linked.
            SDL_Log("Scrap 3D: Android document %s selected; engine file I/O is pending integration.",
                    selected_is_save_destination ? "save destination" : "for opening");
        }

        const bool active = app_active.load();
        if (active && !was_active) {
            vulkan.recreate_swapchain();
        }
        vulkan.set_suspended(!active);
        was_active = active;

        if (active) {
            // Diagnostic tint only until gesture deltas are routed into GHOST.
            const float red = view.touching ? 0.08f : 0.035f;
            const float green = view.pinching ? 0.12f : 0.055f;
            const float blue = view.zoom > 1.05f ? 0.18f : 0.085f;
            if (!vulkan.draw(red, green, blue)) {
                std::fprintf(stderr, "Scrap 3D: Vulkan frame failed; stopping safely.\n");
                running = false;
            }
        }
        else {
            SDL_Delay(50);
        }
    }

    SDL_RemoveEventWatch(handle_app_lifecycle, &app_active);
    vulkan.shutdown();
    SDL_DestroyWindow(window);
    SDL_Vulkan_UnloadLibrary();
    SDL_Quit();
    return 0;
}
