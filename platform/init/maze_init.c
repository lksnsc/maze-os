/* Maze OS — maze-init (PID 1) — v0.1.0 (adaptado para o emulador, Fase 1)
 * Responsabilidade: montar filesystems essenciais, checar a presenca
 * do pacote .mzp, subir o Maze Runtime e desligar quando ele terminar.
 * Build: aarch64-linux-gnu-gcc -static -O2 -o maze-init maze_init.c
 *
 * Adaptacao Fase 1 (2026-12-04) — honesta e documentada:
 * - Os servicos crypto / HAL / permission / network / UI ainda NAO
 *   existem como binarios. O esqueleto anterior tentava executa-los
 *   e eles falhavam silenciosamente com exit 127. Removido.
 * - A verificacao completa do .mzp (hashes + assinatura + manifesto)
 *   acontece no Maze Runtime (/maze-runtime.sh), com busybox
 *   (sha256sum + unzip), porque nao ha Python no initramfs.
 *   A verificacao completa com tools/mzp.py roda no host ANTES de
 *   embutir o .mzp no initramfs (ver docs/EMULATOR_TEST.md).
 * - O PID 1 continua sendo este binario em C. Ele supervisiona o
 *   runtime com waitpid e desliga a maquina quando o runtime termina.
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/wait.h>

#define MAZE_MZP "/apps/launcher.mzp"
#define MAZE_RUNTIME "/maze-runtime.sh"

static int mount_essential(void) {
    mount("proc", "/proc", "proc", 0, NULL);
    mount("sysfs", "/sys", "sysfs", 0, NULL);
    mount("devtmpfs", "/dev", "devtmpfs", 0, NULL);
    mount("tmpfs", "/tmp", "tmpfs", 0, "mode=1777");
    return 0;
}

static int verify_system(void) {
    /* v0.1: so checa presenca do pacote. Hashes + assinatura sao
     * conferidos pelo runtime (busybox). dm-verity de /system ainda
     * nao existe — nao ha /system separado no initramfs v0.1. */
    if (access(MAZE_MZP, R_OK) != 0) {
        printf("[maze-init] FALHA: pacote nao encontrado: %s\n", MAZE_MZP);
        return 1;
    }
    printf("[maze-init] pacote presente: %s\n", MAZE_MZP);
    printf("[maze-init] verificacao completa do .mzp: delegada ao runtime (busybox sha256sum+unzip)\n");
    return 0;
}

int main(void) {
    pid_t pid;
    int status;

    printf("[maze-init] Maze OS v0.1.0 — iniciando (PID 1, emulador)\n");
    mount_essential();
    if (verify_system() != 0) {
        printf("[maze-init] FALHA na verificacao — desligando\n");
        reboot(RB_POWER_OFF);
        return 1;
    }

    /* v0.1: um unico runtime. Servicos (crypto/HAL/permission/
     * network/UI) entram nas Fases 2-3, quando existirem. */
    printf("[maze-init] subindo Maze Runtime: %s\n", MAZE_RUNTIME);
    pid = fork();
    if (pid == 0) {
        execl("/bin/sh", "sh", MAZE_RUNTIME, (char *)NULL);
        printf("[maze-init] FALHA ao executar o runtime\n");
        _exit(127);
    }
    if (pid < 0) {
        printf("[maze-init] FALHA no fork do runtime — desligando\n");
        reboot(RB_POWER_OFF);
        return 1;
    }
    waitpid(pid, &status, 0);
    printf("[maze-init] runtime terminou (status=%d) — desligando\n", status);
    reboot(RB_POWER_OFF);
    return 0;
}
