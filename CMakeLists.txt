cmake_minimum_required(VERSION 3.18)

set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT DEFINED DMOD_MODULE_VERSION)
    set(DMOD_MODULE_VERSION "0.1" CACHE STRING "DMOD module version")
endif()

set(DMOD_MODE "DMOD_MODULE" CACHE STRING "DMOD build mode")
set(DMOD_BUILD_TESTS OFF CACHE BOOL "Build tests")
set(DMOD_BUILD_EXAMPLES OFF CACHE BOOL "Build examples")
set(DMOD_BUILD_TOOLS OFF CACHE BOOL "Build tools")
set(DMOD_BUILD_TEMPLATES OFF CACHE BOOL "Build templates")
option(DMOD_USE_INSTALLED_SDK "Use an installed dmod-dev SDK when available" ON)

# Explicit source paths take precedence over an installed SDK. Resolve DMOD
# before project() so DMOD_TOOLS_NAME can select the compiler in either flow.
set(_dmod_installed_sdk FALSE)
if(DMOD_USE_INSTALLED_SDK AND DMOD_MODE STREQUAL "DMOD_MODULE"
        AND NOT DMOD_DIR AND NOT FETCHCONTENT_SOURCE_DIR_DMOD)
    find_package(dmod CONFIG QUIET)
    if(dmod_FOUND)
        set(_dmod_installed_sdk TRUE)
    endif()
endif()

if(NOT _dmod_installed_sdk)
    if(DEFINED DMOD_DIR AND NOT "${DMOD_DIR}" STREQUAL "")
        set(FETCHCONTENT_SOURCE_DIR_DMOD "${DMOD_DIR}" CACHE PATH "" FORCE)
    endif()
    include(FetchContent)
    FetchContent_Declare(
        dmod
        GIT_REPOSITORY https://github.com/choco-technologies/dmod.git
        GIT_TAG        develop
    )
    FetchContent_MakeAvailable(dmod)
endif()

project(settings VERSION ${DMOD_MODULE_VERSION}
    DESCRIPTION "settings DMOD application module"
    LANGUAGES C CXX)

if(NOT _dmod_installed_sdk)
    set(DMOD_DIR "${dmod_SOURCE_DIR}" CACHE PATH "DMOD source directory")
    set(DMOD_SCRIPTS_DIR "${DMOD_DIR}/scripts" CACHE PATH "DMOD scripts directory")
    include("${DMOD_DIR}/paths.cmake")
    dmod_setup_external_module()
endif()

# Name of the module
set(DMOD_MODULE_NAME        settings)

# Author (should be string)
set(DMOD_AUTHOR_NAME        "Patryk Kubiak")

# Stack size for the module (should be integer)
# (the vault of the networks - dmsecrets with its cryptography - runs on this stack. The wifi tool, which does the same, needs 6144 measured on the
# ESP32-S3 with nothing under it; here the event loop, libdmview and the model are under it too: with 6144 the first "Connect" that created the
# vault ended in a double exception on the T-Deck Pro)
set(DMOD_STACK_SIZE         8192)

# Priority for the thread of the module (should be integer)
set(DMOD_PRIORITY           1)

# Path to the .dmr file - enables release package creation in build/packages/
set(DMOD_DMR_PATH           ${CMAKE_CURRENT_SOURCE_DIR}/settings.dmr)

# List of MAL interfaces implemented by this module (leave empty if none)
set(DMOD_MAL_IMPLS          )

# The pages (views/<screen>/settings.html, screens/<screen>/index.html, each with its .ini for the options of the conversion) become views
# with the fonts and images they draw: dmod converts them at build time (see "Pages" in dmod's scripts/CMakeLists.txt). The page of a kind of
# screen is in a directory named after the screen and ending in its size: the e-paper's is views/epaper-240x320/, the colour one (the rent of
# phoneui, 480 x 700 of the 480x800 screen) screens/480x800/ - its fonts and script are in assets/.
set(DMOD_ASSETS_PATHS       ${CMAKE_CURRENT_SOURCE_DIR}/views ${CMAKE_CURRENT_SOURCE_DIR}/screens)
set(DMOD_ASSETS_SCREENS     epaper-240x320 480x800 800x1280)

# The icon of the application in the launcher: icons/icon.svg (the default one), icons/<screen>/icon.svg for a kind of screen
set(DMOD_ICON_PATH          ${CMAKE_CURRENT_SOURCE_DIR}/icons)

#
#   dmod_add_executable - create an executable module
#   it has the same signature as add_executable,
#   and can be used in the same way after the creation
#   (for example, to link libraries)
#
dmod_add_executable(${DMOD_MODULE_NAME} ${DMOD_MODULE_VERSION}
    # List of source files - can include C and C++ files
    src/settings.c
    src/settings_model.c
    src/wifi_node.c
    src/mesh_node.c
)


# libdmview (0.23.3: the keyboard of a screen without keys is asked for with libdmview_rent_request_text()): the display (or the rent of it) claimed, the channel of the claim. dmdrvi: its types and the Wi-Fi of the driver's contract
# (0x700 range, dmdrvi 2.9; switching the radio off and on: 2.15). dmsecrets: the saved networks. dmosi: the waits.
dmod_link_modules(${DMOD_MODULE_NAME}
    dmdrvi@>=2.15
    dmsecrets
    dmosi
    libdmview@>=0.23.3
    libmeshcore@>=0.1
)

# To depend on another module's headers, use:
#   dmod_link_modules(${DMOD_MODULE_NAME}
#       other_module@1.0
#   )

enable_testing()
add_subdirectory(tests)

# settingsshot: the page on a PC (not shipped; the build of the host)
if(NOT DMOD_TOOLS_NAME OR DMOD_TOOLS_NAME MATCHES "x86_64")
    add_subdirectory(tools/settingsshot)
endif()
