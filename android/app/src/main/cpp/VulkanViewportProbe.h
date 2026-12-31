#pragma once

#include <SDL3/SDL.h>
#include <SDL3/SDL_vulkan.h>
#include <vulkan/vulkan.h>

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace scrap3d::mobile {

/**
 * Minimal Vulkan clear-present loop for the Android SDL host.
 *
 * This validates the SDL native window -> VkSurfaceKHR -> present-capable
 * queue -> swapchain path. It deliberately does not pretend to be Blender's
 * renderer or GHOST context. A later adapter can hand the same surface and
 * device ownership to GHOST once the fork's Vulkan context contract is wired.
 */
class VulkanViewportProbe {
 public:
  bool initialize(SDL_Window *window)
  {
    window_ = window;
    if (!create_instance() || !SDL_Vulkan_CreateSurface(window_, instance_, nullptr, &surface_) ||
        !select_device() || !create_device() || !create_swapchain()) {
      shutdown();
      return false;
    }
    return true;
  }

  bool draw(const float red = 0.035f, const float green = 0.055f, const float blue = 0.085f)
  {
    if (!ready_ || suspended_) {
      return true;
    }

    VkResult result = vkWaitForFences(device_, 1, &frame_fence_, VK_TRUE, UINT64_MAX);
    if (result != VK_SUCCESS) {
      return fail("vkWaitForFences", result);
    }
    vkResetFences(device_, 1, &frame_fence_);

    uint32_t image_index = 0;
    result = vkAcquireNextImageKHR(
        device_, swapchain_, UINT64_MAX, image_available_, VK_NULL_HANDLE, &image_index);
    if (result == VK_ERROR_OUT_OF_DATE_KHR) {
      return recreate_swapchain();
    }
    if (result != VK_SUCCESS && result != VK_SUBOPTIMAL_KHR) {
      return fail("vkAcquireNextImageKHR", result);
    }

    vkResetCommandBuffer(command_buffer_, 0);
    VkCommandBufferBeginInfo begin{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    begin.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    result = vkBeginCommandBuffer(command_buffer_, &begin);
    if (result != VK_SUCCESS) {
      return fail("vkBeginCommandBuffer", result);
    }

    VkImageMemoryBarrier to_transfer{VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER};
    to_transfer.srcAccessMask = 0;
    to_transfer.dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    to_transfer.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    to_transfer.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    to_transfer.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_transfer.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_transfer.image = swapchain_images_[image_index];
    to_transfer.subresourceRange = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
    vkCmdPipelineBarrier(command_buffer_,
                         VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,
                         VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, nullptr, 0, nullptr, 1, &to_transfer);

    VkClearColorValue clear{{red, green, blue, 1.0f}};
    VkImageSubresourceRange range{VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
    vkCmdClearColorImage(
        command_buffer_, swapchain_images_[image_index], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &clear, 1, &range);

    VkImageMemoryBarrier to_present{VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER};
    to_present.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    to_present.dstAccessMask = 0;
    to_present.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    to_present.newLayout = VK_IMAGE_LAYOUT_PRESENT_SRC_KHR;
    to_present.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_present.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_present.image = swapchain_images_[image_index];
    to_present.subresourceRange = range;
    vkCmdPipelineBarrier(command_buffer_,
                         VK_PIPELINE_STAGE_TRANSFER_BIT,
                         VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT,
                         0, 0, nullptr, 0, nullptr, 1, &to_present);

    result = vkEndCommandBuffer(command_buffer_);
    if (result != VK_SUCCESS) {
      return fail("vkEndCommandBuffer", result);
    }

    const VkPipelineStageFlags wait_stage = VK_PIPELINE_STAGE_TRANSFER_BIT;
    VkSubmitInfo submit{VK_STRUCTURE_TYPE_SUBMIT_INFO};
    submit.waitSemaphoreCount = 1;
    submit.pWaitSemaphores = &image_available_;
    submit.pWaitDstStageMask = &wait_stage;
    submit.commandBufferCount = 1;
    submit.pCommandBuffers = &command_buffer_;
    submit.signalSemaphoreCount = 1;
    submit.pSignalSemaphores = &render_finished_;
    result = vkQueueSubmit(queue_, 1, &submit, frame_fence_);
    if (result != VK_SUCCESS) {
      return fail("vkQueueSubmit", result);
    }

    VkPresentInfoKHR present{VK_STRUCTURE_TYPE_PRESENT_INFO_KHR};
    present.waitSemaphoreCount = 1;
    present.pWaitSemaphores = &render_finished_;
    present.swapchainCount = 1;
    present.pSwapchains = &swapchain_;
    present.pImageIndices = &image_index;
    result = vkQueuePresentKHR(queue_, &present);
    if (result == VK_ERROR_OUT_OF_DATE_KHR || result == VK_SUBOPTIMAL_KHR) {
      return recreate_swapchain();
    }
    if (result != VK_SUCCESS) {
      return fail("vkQueuePresentKHR", result);
    }
    return true;
  }

  void set_suspended(const bool suspended)
  {
    suspended_ = suspended;
  }

  bool recreate_swapchain()
  {
    if (device_ == VK_NULL_HANDLE || window_ == nullptr) {
      return false;
    }
    int width = 0;
    int height = 0;
    SDL_GetWindowSizeInPixels(window_, &width, &height);
    if (width <= 0 || height <= 0) {
      suspended_ = true;
      return true;
    }
    suspended_ = false;
    vkDeviceWaitIdle(device_);
    destroy_swapchain();
    return create_swapchain();
  }

  void shutdown()
  {
    if (device_ != VK_NULL_HANDLE) {
      vkDeviceWaitIdle(device_);
      destroy_swapchain();
      if (image_available_ != VK_NULL_HANDLE) vkDestroySemaphore(device_, image_available_, nullptr);
      if (render_finished_ != VK_NULL_HANDLE) vkDestroySemaphore(device_, render_finished_, nullptr);
      if (frame_fence_ != VK_NULL_HANDLE) vkDestroyFence(device_, frame_fence_, nullptr);
      if (command_pool_ != VK_NULL_HANDLE) vkDestroyCommandPool(device_, command_pool_, nullptr);
      vkDestroyDevice(device_, nullptr);
      device_ = VK_NULL_HANDLE;
    }
    if (surface_ != VK_NULL_HANDLE && instance_ != VK_NULL_HANDLE) {
      SDL_Vulkan_DestroySurface(instance_, surface_, nullptr);
      surface_ = VK_NULL_HANDLE;
    }
    if (instance_ != VK_NULL_HANDLE) {
      vkDestroyInstance(instance_, nullptr);
      instance_ = VK_NULL_HANDLE;
    }
    if (vulkan_loaded_) {
      SDL_Vulkan_UnloadLibrary();
      vulkan_loaded_ = false;
    }
    ready_ = false;
  }

  ~VulkanViewportProbe() { shutdown(); }

 private:
  SDL_Window *window_ = nullptr;
  VkInstance instance_ = VK_NULL_HANDLE;
  VkSurfaceKHR surface_ = VK_NULL_HANDLE;
  VkPhysicalDevice physical_device_ = VK_NULL_HANDLE;
  VkDevice device_ = VK_NULL_HANDLE;
  VkQueue queue_ = VK_NULL_HANDLE;
  uint32_t queue_family_ = 0;
  VkSwapchainKHR swapchain_ = VK_NULL_HANDLE;
  VkFormat swapchain_format_ = VK_FORMAT_UNDEFINED;
  VkExtent2D swapchain_extent_{};
  std::vector<VkImage> swapchain_images_;
  VkCommandPool command_pool_ = VK_NULL_HANDLE;
  VkCommandBuffer command_buffer_ = VK_NULL_HANDLE;
  VkSemaphore image_available_ = VK_NULL_HANDLE;
  VkSemaphore render_finished_ = VK_NULL_HANDLE;
  VkFence frame_fence_ = VK_NULL_HANDLE;
  bool vulkan_loaded_ = false;
  bool ready_ = false;
  bool suspended_ = false;

  bool fail(const char *where, const VkResult result)
  {
    std::fprintf(stderr, "Scrap 3D Vulkan probe: %s failed (%d)\n", where, int(result));
    return false;
  }

  bool create_instance()
  {
    if (!SDL_Vulkan_LoadLibrary(nullptr)) {
      std::fprintf(stderr, "Scrap 3D Vulkan loader: %s\n", SDL_GetError());
      return false;
    }
    vulkan_loaded_ = true;
    Uint32 extension_count = 0;
    const char *const *extensions = SDL_Vulkan_GetInstanceExtensions(&extension_count);
    if (extensions == nullptr || extension_count == 0) {
      std::fprintf(stderr, "Scrap 3D Vulkan extensions: %s\n", SDL_GetError());
      return false;
    }
    VkApplicationInfo app{VK_STRUCTURE_TYPE_APPLICATION_INFO};
    app.pApplicationName = "Scrap 3D";
    app.applicationVersion = VK_MAKE_VERSION(0, 1, 0);
    app.pEngineName = "Scrap 3D Android Host Probe";
    app.engineVersion = VK_MAKE_VERSION(0, 1, 0);
    app.apiVersion = VK_API_VERSION_1_0;

    VkInstanceCreateInfo info{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
    info.pApplicationInfo = &app;
    info.enabledExtensionCount = extension_count;
    info.ppEnabledExtensionNames = extensions;
    return fail_if(vkCreateInstance(&info, nullptr, &instance_), "vkCreateInstance");
  }

  bool select_device()
  {
    uint32_t count = 0;
    if (vkEnumeratePhysicalDevices(instance_, &count, nullptr) != VK_SUCCESS || count == 0) {
      std::fprintf(stderr, "Scrap 3D Vulkan: no physical devices found\n");
      return false;
    }
    std::vector<VkPhysicalDevice> devices(count);
    if (vkEnumeratePhysicalDevices(instance_, &count, devices.data()) != VK_SUCCESS) return false;

    for (VkPhysicalDevice candidate : devices) {
      uint32_t family_count = 0;
      vkGetPhysicalDeviceQueueFamilyProperties(candidate, &family_count, nullptr);
      std::vector<VkQueueFamilyProperties> families(family_count);
      vkGetPhysicalDeviceQueueFamilyProperties(candidate, &family_count, families.data());
      for (uint32_t i = 0; i < family_count; ++i) {
        VkBool32 present = VK_FALSE;
        vkGetPhysicalDeviceSurfaceSupportKHR(candidate, i, surface_, &present);
        if ((families[i].queueFlags & VK_QUEUE_GRAPHICS_BIT) && present) {
          VkSurfaceCapabilitiesKHR caps{};
          if (vkGetPhysicalDeviceSurfaceCapabilitiesKHR(candidate, surface_, &caps) != VK_SUCCESS ||
              !(caps.supportedUsageFlags & VK_IMAGE_USAGE_TRANSFER_DST_BIT)) {
            continue;
          }
          physical_device_ = candidate;
          queue_family_ = i;
          return true;
        }
      }
    }
    std::fprintf(stderr, "Scrap 3D Vulkan: no graphics/present queue supports transfer destination images\n");
    return false;
  }

  bool create_device()
  {
    const float priority = 1.0f;
    VkDeviceQueueCreateInfo queue_info{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
    queue_info.queueFamilyIndex = queue_family_;
    queue_info.queueCount = 1;
    queue_info.pQueuePriorities = &priority;
    const char *extensions[] = {VK_KHR_SWAPCHAIN_EXTENSION_NAME};
    VkDeviceCreateInfo info{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};
    info.queueCreateInfoCount = 1;
    info.pQueueCreateInfos = &queue_info;
    info.enabledExtensionCount = 1;
    info.ppEnabledExtensionNames = extensions;
    if (!fail_if(vkCreateDevice(physical_device_, &info, nullptr, &device_), "vkCreateDevice")) {
      return false;
    }
    vkGetDeviceQueue(device_, queue_family_, 0, &queue_);

    VkCommandPoolCreateInfo pool{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};
    pool.flags = VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;
    pool.queueFamilyIndex = queue_family_;
    if (!fail_if(vkCreateCommandPool(device_, &pool, nullptr, &command_pool_), "vkCreateCommandPool")) return false;

    VkCommandBufferAllocateInfo allocate{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
    allocate.commandPool = command_pool_;
    allocate.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    allocate.commandBufferCount = 1;
    if (!fail_if(vkAllocateCommandBuffers(device_, &allocate, &command_buffer_), "vkAllocateCommandBuffers")) return false;

    VkSemaphoreCreateInfo semaphore{VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO};
    if (!fail_if(vkCreateSemaphore(device_, &semaphore, nullptr, &image_available_), "vkCreateSemaphore")) return false;
    if (!fail_if(vkCreateSemaphore(device_, &semaphore, nullptr, &render_finished_), "vkCreateSemaphore")) return false;
    VkFenceCreateInfo fence{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};
    fence.flags = VK_FENCE_CREATE_SIGNALED_BIT;
    if (!fail_if(vkCreateFence(device_, &fence, nullptr, &frame_fence_), "vkCreateFence")) return false;
    return true;
  }

  bool create_swapchain()
  {
    VkSurfaceCapabilitiesKHR caps{};
    if (!fail_if(vkGetPhysicalDeviceSurfaceCapabilitiesKHR(physical_device_, surface_, &caps),
                 "vkGetPhysicalDeviceSurfaceCapabilitiesKHR")) return false;

    uint32_t format_count = 0;
    vkGetPhysicalDeviceSurfaceFormatsKHR(physical_device_, surface_, &format_count, nullptr);
    if (format_count == 0) return false;
    std::vector<VkSurfaceFormatKHR> formats(format_count);
    vkGetPhysicalDeviceSurfaceFormatsKHR(physical_device_, surface_, &format_count, formats.data());
    VkSurfaceFormatKHR chosen = formats[0];
    for (const auto &format : formats) {
      if (format.format == VK_FORMAT_B8G8R8A8_UNORM || format.format == VK_FORMAT_R8G8B8A8_UNORM) {
        chosen = format;
        break;
      }
    }
    swapchain_format_ = chosen.format;

    VkExtent2D extent = caps.currentExtent;
    if (extent.width == UINT32_MAX) {
      int width = 0, height = 0;
      SDL_GetWindowSizeInPixels(window_, &width, &height);
      extent.width = std::clamp(uint32_t(std::max(width, 1)), caps.minImageExtent.width, caps.maxImageExtent.width);
      extent.height = std::clamp(uint32_t(std::max(height, 1)), caps.minImageExtent.height, caps.maxImageExtent.height);
    }
    swapchain_extent_ = extent;
    uint32_t image_count = caps.minImageCount + 1;
    if (caps.maxImageCount > 0 && image_count > caps.maxImageCount) image_count = caps.maxImageCount;

    VkSwapchainCreateInfoKHR info{VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR};
    info.surface = surface_;
    info.minImageCount = image_count;
    info.imageFormat = chosen.format;
    info.imageColorSpace = chosen.colorSpace;
    info.imageExtent = extent;
    info.imageArrayLayers = 1;
    info.imageUsage = VK_IMAGE_USAGE_TRANSFER_DST_BIT;
    info.imageSharingMode = VK_SHARING_MODE_EXCLUSIVE;
    info.preTransform = caps.currentTransform;
    info.compositeAlpha = (caps.supportedCompositeAlpha & VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR)
                              ? VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR
                              : VK_COMPOSITE_ALPHA_INHERIT_BIT_KHR;
    info.presentMode = VK_PRESENT_MODE_FIFO_KHR;
    info.clipped = VK_TRUE;
    if (!fail_if(vkCreateSwapchainKHR(device_, &info, nullptr, &swapchain_), "vkCreateSwapchainKHR")) return false;

    uint32_t actual_count = 0;
    vkGetSwapchainImagesKHR(device_, swapchain_, &actual_count, nullptr);
    swapchain_images_.resize(actual_count);
    if (!fail_if(vkGetSwapchainImagesKHR(device_, swapchain_, &actual_count, swapchain_images_.data()),
                 "vkGetSwapchainImagesKHR")) return false;
    ready_ = true;
    return true;
  }

  void destroy_swapchain()
  {
    ready_ = false;
    if (swapchain_ != VK_NULL_HANDLE) {
      vkDestroySwapchainKHR(device_, swapchain_, nullptr);
      swapchain_ = VK_NULL_HANDLE;
    }
    swapchain_images_.clear();
  }

  bool fail_if(const VkResult result, const char *where)
  {
    return result == VK_SUCCESS ? true : fail(where, result);
  }
};

}  // namespace scrap3d::mobile
