#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

#include "MobileGestureController.h"

#include <algorithm>
#include <cstdio>

int main(int, char **)
{
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_EVENTS)) {
        std::fprintf(stderr, "Scrap 3D: SDL_Init failed: %s\n", SDL_GetError());
        return 1;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Scrap 3D Android Host",
        1280,
        720,
        SDL_WINDOW_RESIZABLE
    );

    if (window == nullptr) {
        std::fprintf(stderr, "Scrap 3D: window creation failed: %s\n", SDL_GetError());
        SDL_Quit();
        return 2;
    }

    SDL_Renderer *renderer = SDL_CreateRenderer(window, nullptr);
    if (renderer == nullptr) {
        std::fprintf(stderr, "Scrap 3D: renderer creation failed: %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        SDL_Quit();
        return 3;
    }

    scrap3d::mobile::MobileGestureController gestures;
    scrap3d::mobile::ViewportGestureState view;
    bool running = true;
    while (running) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_EVENT_QUIT ||
                (event.type == SDL_EVENT_KEY_DOWN && event.key.key == SDLK_ESCAPE)) {
                running = false;
            }
            gestures.handle(event, view);
        }

        int width = 0;
        int height = 0;
        SDL_GetRenderOutputSize(renderer, &width, &height);
        SDL_SetRenderDrawColor(renderer, 18, 22, 31, 255);
        SDL_RenderClear(renderer);

        // Stage 3 touch-input visual probe. These controls exercise the gesture
        // adapter only; they are not yet connected to Blender's viewport.
        const float zoom_width = std::clamp(240.0f * view.zoom, 48.0f, 720.0f);
        SDL_SetRenderDrawColor(renderer, 70, 145, 255, 255);
        SDL_FRect zoom_bar = {24.0f, 24.0f, zoom_width, 8.0f};
        SDL_RenderFillRect(renderer, &zoom_bar);

        const float center_x = width * 0.5f + view.pan_x * 300.0f;
        const float center_y = height * 0.5f + view.pan_y * 300.0f;
        const float orbit_x = static_cast<float>(static_cast<int>(view.orbit_x) % 360);
        const float orbit_y = static_cast<float>(static_cast<int>(view.orbit_y) % 360);
        SDL_SetRenderDrawColor(renderer, 100, 190, 255, 255);
        SDL_FRect orbit_marker = {center_x + orbit_x - 10.0f, center_y + orbit_y - 10.0f, 20.0f, 20.0f};
        SDL_RenderFillRect(renderer, &orbit_marker);

        SDL_SetRenderDrawColor(renderer, view.touching ? 80 : 55, view.pinching ? 220 : 130, 180, 255);
        SDL_FRect touch_status = {24.0f, 44.0f, view.touching ? 180.0f : 80.0f, 6.0f};
        SDL_RenderFillRect(renderer, &touch_status);

        SDL_RenderPresent(renderer);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
