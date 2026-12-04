# Maze OS — Tela de bloqueio

> **Nota (2026-12-04):** o desenho de card ambiental descrito nas
> seções abaixo foi substituído pela tela estilo iOS + autenticação
> mínima documentada em "Tela de bloqueio refeita (v20–v22)" no fim
> deste arquivo. As seções antigas ficam como histórico.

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

## Tela de bloqueio refeita (v20–v22, 2026-12-04) — SUBSTITUI o card ambiental acima

O print do usuário mostrava a tela de PIN com TUDO ao mesmo tempo:
abas PIN/Senha/Rosto/Digital, ícone de digital no teclado + botão
grande abaixo, textos "IMPRESSÃO DIGITAL" / "Toque no sensor" e o
"PIN de demonstração: 1234" escrito na tela. O card ambiental da
tela inicial ("S EXTA" cortado, saudação, estatísticas) também foi
considerado ridículo. Tudo abaixo substitui esse desenho.

### Regra central
A tela de bloqueio mostra APENAS os métodos configurados em
Ajustes — nunca todas as opções juntas. Minimalismo extremo: só o
método ativo, sem textos explicativos, sem elementos duplicados, sem
o PIN escrito em lugar nenhum. Valores de demo (PIN `1234`, senha
`maze`) continuam valendo, mas nunca aparecem em nenhuma tela.

### Tela inicial estilo iOS (substitui o card ambiental)
- Sem card: sem caixa de dia da semana, sem saudação, sem bloco de
  estatísticas. No lugar: **data + relógio grande no topo**,
  notificações abaixo, atalhos nos cantos inferiores.
- **Relógio personalizável** em Ajustes › Bloqueio de tela: fonte
  (Grotesk/Inter/Mono), tamanho (Pequeno/Médio/Grande), cor
  (Claro/Escuro/Cinza) e peso (Fino/Normal/Negrito).
- **Atalhos iOS:** telefone (canto inferior esquerdo) e câmera
  (canto inferior direito). A câmera abre direto da tela de
  bloqueio, sem desbloquear (como no iOS); o telefone abre o
  discador após o desbloqueio.
- **Notificações deslizáveis:** um cartão por notificação, com
  horário de chegada ("agora", "há 5 min", "ontem, 11:03") e ordem
  por urgência (chamadas perdidas > mensagens > emails > resto).
  Arrastar o cartão para o lado dispensa a notificação.
- **Privacidade:** com a chave "Exibir conteúdo privado" DESLIGADA
  (padrão), o cartão mostra só ícone, app e horário. Com ela
  LIGADA, mostra título + texto. Nunca os dois formatos ao mesmo
  tempo — ícones discretos OU resumos, nunca os dois.

### Autenticação mínima
- Padrão: PIN como método principal (teclado + bolinhas, sem abas).
- Troca de método: UM único controle discreto ("Outro método"),
  que só aparece se mais de um método estiver configurado.
- Digital: UM único sensor discreto (40 px), só se houver digital
  registrada; sem rótulo, sem texto, sem botão grande.
- Rosto: só o ícone discreto no topo, se houver rosto registrado;
  o selo de check continua pequeno (48 px) e some sozinho.
- Trava de 15 s após 3 erros continua valendo.
- Auto-desbloqueio obedece às chaves em todo o sistema: PIN/senha
  (padrão SIM — vai direto ao launcher; com NÃO, o código correto
  pede confirmação "Desbloquear") e rosto (padrão NÃO — o rosto só
  pré-autentica e o swipe entra; com SIM, vai direto ao launcher).

### Primeiro desbloqueio após ligar/reiniciar — A SENHA É EXIGIDA
- Ao ligar/reiniciar (no PWA: ao abrir após o boot), digital e
  rosto ficam DESATIVADOS até o primeiro desbloqueio com a senha
  alfanumérica (`maze`). Implementado como flag de boot: enquanto
  ativa, o indicador de rosto mostra indisponível e o sensor de
  digital não desbloqueia; a tela de autenticação mostra só o campo
  de senha. Após o primeiro desbloqueio com a senha, a biometria
  volta a funcionar normalmente.
- Depois da animação do labirinto, a tela de bloqueio já nasce
  nesse estado de "primeiro desbloqueio".

### Ajustes › Bloqueio de tela (com portão)
- **Portão: SOMENTE a senha alfanumérica** — o PIN não abre as
  configurações de segurança, nem digital ou rosto.
- Privacidade: "Exibir conteúdo privado das notificações com a tela
  bloqueada" (padrão NÃO) + "Ícones de notificações".
- Tempo de bloqueio: 15 s / 30 s / 1 min / 2 min / 5 min / 10 min /
  30 min / Nunca (padrão 30 s; controla o travamento por
  inatividade).
- Opções de segurança: métodos disponíveis (deslizar para cima,
  PIN, senha alfanumérica — configuráveis, ao menos um ligado).
- "Desbloquear a tela automaticamente ao inserir PIN ou senha
  alfanumérica" (padrão SIM).
- "Bloquear a tela ao pressionar o botão power": "Imediatamente"
  (padrão) ou "Após 5 s ao escurecer".
- Relógio da tela de bloqueio (fonte, tamanho, cor, peso).
- Alterar PIN e Alterar senha (pelo fluxo de 3 passos, abaixo).

### Ajustes › Biometria (com portão)
- **Portão: senha alfanumérica — ou a senha-mestre, quando
  definida** (a senha-mestre substitui a alfanumérica aqui;
  Bloqueio de tela continua com a alfanumérica). PIN, digital e
  rosto nunca abrem.
- Impressões digitais: registro e validação em 3 passos guiados
  (simulação), até 4 registros, com lista e remoção. Padrão: 1
  digital registrada (demo).
- "Exigir digital durante compras na Maze Store" (padrão NÃO).
- "Desbloquear automaticamente com o rosto" (padrão NÃO).
- Reconhecimento facial: registro em 3 passos, até 2 registros —
  o segundo foca em aprimorar o primeiro e é opcional. Padrão: 1
  rosto registrado (demo).
- "Aumentar o brilho durante o reconhecimento facial" (padrão NÃO).
- Remover digitais / remover rosto cadastrado.

### Senha-mestre (v22, 2026-12-04)
- Nova opção "Senha-mestre" em Ajustes › Biometria. Sem ela,
  ninguém altera NADA em Biometria: qualquer alteração (cadastrar/
  remover digital, cadastrar/remover rosto, qualquer chave) exige
  a senha-mestre — ela é o portão da seção.
- **NADA passa por cima dela:** sem desvio por PIN, digital,
  rosto, recuperação ou redefinição. Não existe "esqueci a senha".
  A única forma de alterá-la é digitando a senha-mestre atual +
  o fluxo de 3 passos para a nova.
- Estado inicial: NENHUMA senha-mestre definida (mostra "Não
  definida" + "Definir senha-mestre"). A primeira definição passa
  pelo portão atual (senha alfanumérica) + o fluxo de 3 passos.
  Depois de definida, a senha-mestre passa a ser o portão de
  Biometria.
- A senha-mestre NÃO desbloqueia o aparelho (o desbloqueio
  continua com PIN/senha/rosto/digital conforme as regras); ela
  protege as ALTERAÇÕES de segurança.

### Fluxo de 3 passos para TODAS as senhas (v22)
Vale para criar OU alterar qualquer uma das três senhas
(senha-mestre, PIN, senha alfanumérica), em qualquer lugar do
sistema:
1. **Escolher** a nova senha (PIN: 4 dígitos; demais: mínimo de
   4 caracteres).
2. **Confirmar** (redigitar; tem que coincidir — se não coincidir,
   volta ao passo 1 com erro).
3. **Alerta OBRIGATÓRIO com cooldown de 5 s** informando o risco
   de perder o acesso ao aparelho, aos dados e aos ajustes. O
   botão de confirmação fica DESATIVADO por 5 s, com contagem
   regressiva visível; só depois dos 5 s o usuário pode confirmar
   e a senha é salva.
- Para ALTERAR, há um passo 0: digitar a senha atual primeiro.
- Os valores de demo (PIN `1234`, senha `maze`) continuam até
  serem alterados por esse fluxo.

## Refinamentos v23 (2026-12-04) — elementos flat na tela de bloqueio

A tela de bloqueio permanece EXATAMENTE como está (estrutura e
aparência: data, relógio grande, cartões de notificação, atalhos de
telefone/câmera, deslize para cima, papel de parede). Só os elementos
flat foram aplicados nela:

- **Relógio centralizado** com a fonte flat do tema (Space Grotesk,
  com fallback local — ver `DESIGN_SYSTEM.md` §15).
- **Cartões de notificação flat** adaptados ao tema (fundo
  `rgba(247,248,248,.92)`, raio 14 px, texto `#1D1F21`; ícones 34 px,
  raio 8 px).
- **Ícone de rosto centralizado no topo**, sem nenhum aviso de texto
  ("Rosto reconhecido" e afins foram removidos — só o ícone com a
  animação de check é válido).
- **Faixa de clima na tela de bloqueio** (ver `WEATHER.md`): esferas
  translúcidas + temperatura + condição, centralizada abaixo do
  relógio. Controlada por Ajustes › Bloqueio de tela › "Mostrar o
  clima na tela de bloqueio" (padrão: ligada). Só exibição — não
  desbloqueia.

## Senha-mestre sem senha de bloqueio (v23, 2026-12-04)

Se o bloqueio de tela ficar sem senha (só deslizar), a senha-mestre
CONTINUA sendo exigida para pagamentos (Maze Store) e outras opções
de segurança — o modo sem senha não desativa os portões da
senha-mestre. Na Maze Store, quando há senha-mestre definida, a
compra pede a senha-mestre PRIMEIRO (verificação com 3 tentativas
erradas → 15 s de bloqueio); só depois segue o fluxo de digital
(se `storeFinger` estiver ligado). O portão de Biometria continua
exigindo a senha-mestre (ou a senha alfanumérica, se ainda não
houver senha-mestre definida).
