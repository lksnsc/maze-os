/* Maze OS — Maze HAL v1
 * Contrato entre sistema e hardware. App nunca inclui este header.
 * Só serviços de sistema chamam a HAL.
 */
#ifndef MAZE_HAL_H
#define MAZE_HAL_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    MAZE_HAL_OK = 0,
    MAZE_HAL_ERR_NOT_SUPPORTED = -1,
    MAZE_HAL_ERR_NO_DEVICE = -2,
    MAZE_HAL_ERR_PERMISSION = -3,
    MAZE_HAL_ERR_IO = -4,
} maze_hal_result_t;

typedef enum {
    MAZE_SOC_UNKNOWN = 0,
    MAZE_SOC_QUALCOMM,
    MAZE_SOC_EXYNOS,
    MAZE_SOC_MEDIATEK,
    MAZE_SOC_KIRIN,
    MAZE_SOC_UNISOC,
    MAZE_SOC_VIRTIO, /* emulador QEMU */
} maze_soc_t;

typedef struct {
    maze_soc_t soc;
    const char *soc_name;
    const char *hal_version; /* ex.: "1.0.0" */
    uint32_t api_version;    /* ex.: 1 */
} maze_hal_info_t;

/* Ciclo de vida: init é chamado uma vez pelo serviço de sistema. */
maze_hal_result_t maze_hal_init(const maze_hal_info_t *info);
maze_hal_result_t maze_hal_shutdown(void);
maze_hal_result_t maze_hal_get_info(maze_hal_info_t *out);

/* Display — via DRM/KMS, nunca framebuffer direto pelo app */
typedef struct {
    uint32_t width;
    uint32_t height;
    uint32_t refresh_hz;
    uint32_t brightness; /* 0-100 */
} maze_hal_display_t;
maze_hal_result_t maze_hal_display_get(maze_hal_display_t *out);
maze_hal_result_t maze_hal_display_set_brightness(uint32_t pct);

/* Audio */
maze_hal_result_t maze_hal_audio_set_volume(uint32_t pct);
maze_hal_result_t maze_hal_audio_mute(int mute);

/* Power */
typedef struct {
    uint32_t level_pct;
    int charging;
    int32_t temp_milli_c;
} maze_hal_power_t;
maze_hal_result_t maze_hal_power_get(maze_hal_power_t *out);

/* Storage — criptografia é do sistema, não da HAL */
maze_hal_result_t maze_hal_storage_health(uint32_t *wear_pct);

/* Radio / sensores / camera / GPU: interfaces versionadas.
 * v1 expõe só o mínimo. Cada uma ganha um header próprio em v1.1:
 *   maze_hal_radio.h, maze_hal_camera.h, maze_hal_gpu.h, maze_hal_sensors.h
 * Nenhuma delas permite acesso direto sem passar pelo Permission Manager.
 */

#ifdef __cplusplus
}
#endif
#endif /* MAZE_HAL_H */
