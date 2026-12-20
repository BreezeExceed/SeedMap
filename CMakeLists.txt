cmake_minimum_required(VERSION 3.22)

set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
set(CMAKE_CXX_COMPILER_TARGET "aarch64-linux-android28")

project(ChunkBaseUI VERSION 1.5.8 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

set(PRELOADER_SO "" CACHE FILEPATH "Exact ARM64 libpreloader.so supplied with LeviLauncher")
if(NOT PRELOADER_SO OR NOT EXISTS "${PRELOADER_SO}")
    message(FATAL_ERROR "Set PRELOADER_SO to the exact ARM64 libpreloader.so path")
endif()

add_library(chunkbase_ui SHARED
    src/main.cpp
    src/RuntimeState.cpp
    src/RuntimeLog.cpp
    src/RuntimeSupport.cpp
    src/ModContextResolver.cpp
    src/TextUtil.cpp
    src/JniHelpers.cpp
    src/ActivityResolver.cpp
    src/SettingsStorage.cpp
    src/ResponsiveLayout.cpp
    src/WebViewCommon.cpp
    src/IconData.cpp
    src/ChunkBaseChrome.cpp
    src/AdBlockClientDex.cpp
    src/AdBlockData.cpp
    src/AdBlocker.cpp
    src/AndroidWebViewController.cpp
    src/WebsiteChrome.cpp
    src/WebsiteWebViewController.cpp
    src/FloatingButtonController.cpp
    src/DrawCommandAppender.cpp
    src/ModMenuBridgeHooks.cpp
)

set_target_properties(chunkbase_ui PROPERTIES
    OUTPUT_NAME "chunkbase_ui"
    PREFIX "lib"
    SUFFIX ".so"
    BUILD_RPATH ""
    INSTALL_RPATH ""
    SKIP_BUILD_RPATH TRUE
)

target_include_directories(chunkbase_ui PRIVATE
    include
    third_party/minjni
)

target_compile_options(chunkbase_ui PRIVATE
    --target=aarch64-linux-android28
    -fvisibility=hidden
    -fvisibility-inlines-hidden
    -fno-exceptions
    -fno-rtti
    -fno-stack-protector
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
    -ffreestanding
    -mno-outline-atomics  # Keep ARM64 atomic RMW ops inline; Android does not provide __aarch64_swp*_acq_rel
    -nostdinc++
    -Wall
    -Wextra
    -Wpedantic
    -Werror
)

target_link_options(chunkbase_ui PRIVATE
    --target=aarch64-linux-android28
    -fuse-ld=lld
    -nostdlib
    -nodefaultlibs
    "LINKER:-s"
    "LINKER:--build-id=sha1"
    "LINKER:-z,max-page-size=16384"
    "LINKER:--no-undefined"
)

target_link_libraries(chunkbase_ui PRIVATE "${PRELOADER_SO}" log)

configure_file(
    "${CMAKE_CURRENT_SOURCE_DIR}/manifest.json.in"
    "${CMAKE_CURRENT_BINARY_DIR}/manifest.json"
    COPYONLY
)

set(PACKAGE_ROOT "${CMAKE_CURRENT_BINARY_DIR}/package")
set(PACKAGE_DIR "${PACKAGE_ROOT}/chunkbase_ui")
set(PACKAGE_FILE "${CMAKE_CURRENT_BINARY_DIR}/ChunkBaseUI_1.5.8.levipack")

add_custom_target(levi_package
    COMMAND "${CMAKE_COMMAND}" -E rm -rf "${PACKAGE_ROOT}"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${PACKAGE_DIR}/config"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${PACKAGE_DIR}/resources"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${PACKAGE_DIR}/resources/adblock"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${PACKAGE_DIR}/resources/buttons"
    COMMAND "${CMAKE_COMMAND}" -E copy "$<TARGET_FILE:chunkbase_ui>" "${PACKAGE_DIR}/libchunkbase_ui.so"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_BINARY_DIR}/manifest.json" "${PACKAGE_DIR}/manifest.json"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/config/config.json" "${PACKAGE_DIR}/config/config.json"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/config/config.schema.json" "${PACKAGE_DIR}/config/config.schema.json"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/chunkbase_button.png" "${PACKAGE_DIR}/resources/chunkbase_button.png"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/compatibility/target.json" "${PACKAGE_DIR}/resources/compatibility.json"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/adblock/hosts.txt" "${PACKAGE_DIR}/resources/adblock/hosts.txt"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/adblock/url_tokens.txt" "${PACKAGE_DIR}/resources/adblock/url_tokens.txt"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/buttons/template_bfr.png" "${PACKAGE_DIR}/resources/buttons/template_bfr.png"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/buttons/template_aft.png" "${PACKAGE_DIR}/resources/buttons/template_aft.png"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/buttons/chest_minecart.svg" "${PACKAGE_DIR}/resources/buttons/chest_minecart.svg"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/buttons/chest_minecart_bfr.png" "${PACKAGE_DIR}/resources/buttons/chest_minecart_bfr.png"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/resources/buttons/chest_minecart_aft.png" "${PACKAGE_DIR}/resources/buttons/chest_minecart_aft.png"
    COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/LICENSE.txt" "${PACKAGE_DIR}/LICENSE.txt"
    COMMAND python3 "${CMAKE_CURRENT_SOURCE_DIR}/scripts/repack-deterministic.py" --root "${PACKAGE_DIR}" --output "${PACKAGE_FILE}"
    DEPENDS chunkbase_ui
    VERBATIM
)
