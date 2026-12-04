# Maze OS — Suporte por SoC

## Estratégia

Um único Maze OS, vários plugins HAL. Nenhum SoC define a arquitetura.
Cada SoC é um plugin isolado, com riscos documentados.

Ordem de trabalho: **emulador primeiro, hardware real depois.**
Nenhum SoC entra na lista de “suportado” sem BSP + boot + testes naquele hardware.

## Matriz

| SoC | GPU | Status Fase 0 | Maior risco |
|---|---|---|---|
| Qualcomm Snapdragon | Adreno | HAL a definir | Drivers GPU/modem fechados, blobs |
| Samsung Exynos | Mali / Xclipse | HAL a definir | Documentação e BSP por modelo |
| MediaTek Dimensity | Mali | HAL a definir | ISP/câmera fechados, BSP por modelo |
| Kirin (HiSilicon) | Mali | HAL a definir | Acesso a BSP e restrições de fornecimento |
| UNISOC | Mali / PowerVR | HAL a definir | Documentação escassa, BSP por modelo |
| QEMU virt (emulador) | virtio-gpu | **Alvo Fase 1** | Nenhum — é o ambiente de testes |

## Por que é difícil

- GPU, modem, ISP de câmera e NPU de quase todos esses SoCs dependem
  de firmware/blob fechado do fabricante.
- Bootloader bloqueado na maioria dos aparelhos de varejo.
- Cada modelo tem device tree, painel, bateria e sensores diferentes.
  “Snapdragon 8 Gen 3” não é um aparelho. É uma família.

Por isso o Maze OS não promete “compatível com todos os smartphones”
na v1.0. Promete: arquitetura que permite adicionar um modelo por vez,
com BSP documentado e testado.

## Regras por SoC

1. Driver mainline primeiro. Blob só se não houver alternativa, isolado
   na HAL, marcado como `BLOB — risco documentado`.
2. Nenhum blob com acesso à rede.
3. Nenhum blob sem versão, origem e hash registrados.
4. Modem isolado: o processador de rádio nunca acessa a memória do
   sistema principal sem IOMMU.
5. Se o fabricante não libera o necessário, o modelo fica como
   “não suportado”, não como “suportado com gambiarra”.

## Aparelho de referência (a escolher na Fase 2)

Critérios:
- Bootloader desbloqueável
- Suporte mainline Linux razoável
- Documentação / comunidade ativa
- Painel, Wi-Fi e GPU com driver aberto ou Mesa

Candidatos a avaliar na Fase 2 (não é promessa):
dispositivos com suporte mainline já conhecido, e o próprio QEMU virt
como referência permanente.
