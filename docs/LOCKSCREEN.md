# Maze OS — Tela de bloqueio

Referência visual: `workspace/user/files/1000002844_12_5nws.jpg`
(papel de parede fotográfico ambiente + cartão inferior branco com
dia em tipografia display, mensagem, resumo do sistema e ícones).

## Design — ambiente
- A tela de bloqueio é **ambiente**: o papel de parede ocupa a
  tela toda e o conteúdo vive sobre ele.
- Topo: relógio grande (Space Grotesk), data, ícones de
  notificações não lidas (com selo) e status (Wi-Fi, bateria).
- Ícones de notificações **totalmente discretos**: pelo menos
  50% menores, fixados no **canto inferior esquerdo do cartão**,
  sem selo de contagem. Sempre que uma notificação é lida ou
  dispensada na gaveta, o ícone some na hora.
- Cartão inferior: dia da semana em tipografia display (primeira
  letra emoldurada, como na referência), mensagem do sistema em
  monospace, resumo básico (chamadas perdidas, mensagens não
  lidas, bateria), atalhos rápidos de apps e "Deslize para cima
  para desbloquear". O botão `+` fica num recorte curvo na borda
  superior do cartão (como na referência) e expande o resumo
  (alarme, clima, armazenamento, privacidade).
- O papel de parede vive **só** na tela de bloqueio. A homescreen
  continua em tom liso, sem plano de fundo (decisão do usuário).

## Gestos
- **Deslizar para cima:** se o rosto já foi reconhecido, vai
  direto para a tela inicial. Senão, abre o pinpad / desbloqueio.
- **Deslizar para baixo no pinpad:** volta ao cartão.
- Nenhum outro gesto funciona com a tela bloqueada.
- "Bloquear" na gaveta trava o telefone imediatamente.

## Desbloqueio — automático
- **PIN (4 dígitos):** o desbloqueio é automático ao completar
  os 4 dígitos corretos — sem botão de confirmar. PIN errado:
  vibração visual (shake), contador de tentativas.
- **Senha alfanumérica:** desbloqueia sozinha quando o texto
  digitado coincide com a senha; botão "Desbloquear" como
  alternativa.
- **Rosto — sempre ativo:** ícone discreto na parte superior da
  tela, com anel pulsante enquanto procura o rosto. Ao reconhecer
  um rosto confiável, uma animação de check (círculo + ✓ em
  verde, com física de mola) aparece no centro da tela — e o
  usuário **permanece na tela de bloqueio**. Arrastar o dedo
  para cima depois disso vai direto para a tela inicial (como o
  Face ID do iPhone: reconhece, mostra o check, o swipe entra).
  Tocar no ícone do rosto reinicia a procura.
- **Digital — sempre abaixo do teclado:** o leitor aparece
  assim que a tela é deslizada, logo abaixo do teclado de
  PIN/senha. Toque e segure (~0,9 s) até o botão inverter —
  no aparelho real usa o leitor biométrico.
- PIN e Senha são os métodos principais (abas do pinpad e
  Ajustes); Rosto e Digital ficam sempre ativos como alternativa.

## Segurança — em primeiro lugar, sempre
- Biometria (rosto/digital) **sempre** exige PIN de reserva.
- 3 tentativas erradas de PIN → bloqueio de 15 s.
- A tela trava imediatamente ao apagar/bloquear; nada do
  conteúdo dos apps vaza na tela de bloqueio além de ícones e
  contagens (sem prévia de mensagem).
- O método padrão é o PIN; a troca de método e de PIN fica em
  Ajustes › Tela de bloqueio.

## Configurações — rota e papel de parede
- Ajustes › Tela de bloqueio: método principal de desbloqueio
  (PIN ou Senha), alterar PIN, papel de parede. Rosto e Digital
  ficam sempre ativos e não aparecem como método a escolher.
- Papéis de parede dedicados (só para a tela de bloqueio):
  Praça (padrão, tons quentes como a referência), Mar, Noite —
  e **customizado**: escolha uma cor e o sistema gera o ambiente.
- O papel de parede customizado nunca sai da área dedicada:
  não afeta homescreen, apps ou Recentes.
