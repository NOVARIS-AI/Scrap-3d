#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#include <SDL3/SDL_vulkan.h>

#include "MobileGestureController.h"
#include "VulkanViewportProbe.h"

#include <atomic>
#include <cstdio>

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
