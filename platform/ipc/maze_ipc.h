/* Maze OS — Maze IPC v1 — esqueleto
 * Transporte: Unix socket. Toda chamada carrega identidade do chamador.
 * Sem chamada anônima. Sem broadcast irrestrito.
 */
#ifndef MAZE_IPC_H
#define MAZE_IPC_H
#include <stdint.h>
#define MAZE_IPC_VERSION 1
#define MAZE_IPC_MAX_SERVICE 64
#define MAZE_IPC_MAX_METHOD 64

typedef struct {
    uint32_t version;      /* = 1 */
    uint32_t caller_uid;   /* preenchido pelo kernel, não pelo chamador */
    uint32_t caller_pid;
    char service[MAZE_IPC_MAX_SERVICE]; /* ex.: "maze.permission.v1" */
    char method[MAZE_IPC_MAX_METHOD];   /* ex.: "request" */
    uint32_t payload_len;
} maze_ipc_header_t;

/* Serviços versionados v1:
 *  maze.permission.v1  — request / revoke / check
 *  maze.camera.v1      — open / capture / close
 *  maze.network.v1     — firewall status / regras por app
 *  maze.crypto.v1      — seal / unseal
 */
#endif
