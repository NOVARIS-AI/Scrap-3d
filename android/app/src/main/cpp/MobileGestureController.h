#pragma once

#include <SDL3/SDL.h>

#include <cmath>
#include <cstdint>

namespace scrap3d::mobile {

struct ViewportGestureState {
  float orbit_x = 0.0f;
  float orbit_y = 0.0f;
  float pan_x = 0.0f;
  float pan_y = 0.0f;
  float zoom = 1.0f;
  bool touching = false;
  bool pinching = false;
};

/**
 * Touch-first gesture adapter for the Android host.
 *
 * One finger: orbit.
 * Two fingers: pan using the midpoint and zoom using the distance delta.
 *
 * The output is intentionally renderer-independent. The later GHOST bridge
 * can translate these deltas into Blender window events/operators without
 * changing shared editor or scene code.
 */
class MobileGestureController {
 public:
  void reset()
  {
    finger_count_ = 0;
    previous_distance_ = 0.0f;
    previous_mid_x_ = 0.0f;
    previous_mid_y_ = 0.0f;
  }

  void handle(const SDL_Event &event, ViewportGestureState &state)
  {
    switch (event.type) {
      case SDL_EVENT_FINGER_DOWN:
        if (finger_count_ < 2) {
          fingers_[finger_count_] = {event.tfinger.fingerID, event.tfinger.x, event.tfinger.y};
          ++finger_count_;
        }
        state.touching = finger_count_ > 0;
        state.pinching = finger_count_ == 2;
        if (finger_count_ == 2) {
          previous_distance_ = distance(fingers_[0], fingers_[1]);
          previous_mid_x_ = (fingers_[0].x + fingers_[1].x) * 0.5f;
          previous_mid_y_ = (fingers_[0].y + fingers_[1].y) * 0.5f;
        }
        break;

      case SDL_EVENT_FINGER_MOTION: {
        Finger *finger = find(event.tfinger.fingerID);
        if (finger == nullptr) {
          break;
        }
        const float old_x = finger->x;
        const float old_y = finger->y;
        finger->x = event.tfinger.x;
        finger->y = event.tfinger.y;
        if (finger_count_ == 1) {
          state.orbit_x += (finger->x - old_x) * 360.0f;
          state.orbit_y += (finger->y - old_y) * 360.0f;
        }
        else if (finger_count_ == 2) {
          const float midpoint_x = (fingers_[0].x + fingers_[1].x) * 0.5f;
          const float midpoint_y = (fingers_[0].y + fingers_[1].y) * 0.5f;
          const float current_distance = distance(fingers_[0], fingers_[1]);
          state.pan_x += midpoint_x - previous_mid_x_;
          state.pan_y += midpoint_y - previous_mid_y_;
          if (previous_distance_ > 0.001f) {
            state.zoom = clamp(state.zoom * (current_distance / previous_distance_), 0.2f, 5.0f);
          }
          previous_distance_ = current_distance;
          previous_mid_x_ = midpoint_x;
          previous_mid_y_ = midpoint_y;
        }
        break;
      }

      case SDL_EVENT_FINGER_UP:
        remove(event.tfinger.fingerID);
        state.touching = finger_count_ > 0;
        state.pinching = finger_count_ == 2;
        if (finger_count_ == 2) {
          previous_distance_ = distance(fingers_[0], fingers_[1]);
          previous_mid_x_ = (fingers_[0].x + fingers_[1].x) * 0.5f;
          previous_mid_y_ = (fingers_[0].y + fingers_[1].y) * 0.5f;
        }
        break;
      default:
        break;
    }
  }

 private:
  struct Finger {
    SDL_FingerID id = 0;
    float x = 0.0f;
    float y = 0.0f;
  };

  Finger fingers_[2]{};
  int finger_count_ = 0;
  float previous_distance_ = 0.0f;
  float previous_mid_x_ = 0.0f;
  float previous_mid_y_ = 0.0f;

  static float distance(const Finger &a, const Finger &b)
  {
    const float dx = a.x - b.x;
    const float dy = a.y - b.y;
    return std::sqrt(dx * dx + dy * dy);
  }

  static float clamp(const float value, const float minimum, const float maximum)
  {
    return value < minimum ? minimum : (value > maximum ? maximum : value);
  }

  Finger *find(const SDL_FingerID id)
  {
    for (int i = 0; i < finger_count_; ++i) {
      if (fingers_[i].id == id) {
        return &fingers_[i];
      }
    }
    return nullptr;
  }

  void remove(const SDL_FingerID id)
  {
    for (int i = 0; i < finger_count_; ++i) {
      if (fingers_[i].id == id) {
        for (int j = i; j + 1 < finger_count_; ++j) {
          fingers_[j] = fingers_[j + 1];
        }
        --finger_count_;
        return;
      }
    }
  }
};

}  // namespace scrap3d::mobile
