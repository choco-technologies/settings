# settingsshot - the page of Settings drawn on a PC (host only): the real view, the real model (src/settings_model.c) and a radio that is made up (see main.c)
set(DMOD_MODULE_NAME        settingsshot)
set(DMOD_AUTHOR_NAME        "Patryk Kubiak")
set(DMOD_STACK_SIZE         8192)
set(DMOD_PRIORITY           0)
set(DMOD_DMR_PATH           ${CMAKE_CURRENT_SOURCE_DIR}/settingsshot.dmr)
set(DMOD_MAL_IMPLS          )
set(DMOD_ASSETS_PATHS       "")
set(DMOD_ICON_PATH          "")

dmod_add_executable(${DMOD_MODULE_NAME} ${DMOD_MODULE_VERSION}
    main.c
    ../../src/settings_model.c
)
target_include_directories(${DMOD_MODULE_NAME} PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/../../src)

dmod_link_modules(${DMOD_MODULE_NAME}
    dmdrvi@>=2.15
    dmutc
    dmosi
    libdmview@>=0.23.3
)
