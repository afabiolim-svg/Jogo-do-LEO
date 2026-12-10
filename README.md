# 🌲 Léo na Floresta

Jogo multijogador 3D no navegador. Léo se perdeu na mata e a noite vem vindo: junte lenha para acender uma fogueira, construa uma cabana e sobreviva aos lobos que aparecem à noite.

## Como jogar

1. Instale a dependência:

   ```bash
   pip install -r requirements.txt
   ```

2. Inicie o servidor:

   ```bash
   python servidor.py
   ```

3. O servidor mostra um endereço como `http://192.168.0.10:8080`. Todos os jogadores (máximo de 5 por partida) abrem esse mesmo endereço no celular ou PC, conectados no **mesmo Wi-Fi**.

> No celular, jogue na horizontal.

## Controles

- **Mover:** joystick na tela ou `WASD`
- **Ação:** `F`
- **Pular:** `Espaço`
- **Atacar:** `E`, `Enter` ou clique
- **Comer/beber:** `U`
- Também há botões na tela para atacar, atirar flecha, pular, pescar, criar itens, personalizar o Léo e conversar no chat.

## Níveis

- **Nível 1:** junte lenha e acenda uma fogueira.
- **Nível 2:** reúna lenha, cipó e pedra e construa uma cabana.
- **Nível 3:** depois da cabana, os lobos começam a chegar — apenas à noite. Guarde suprimentos na cabana para ganhar mais vida e afie o machado para causar mais dano.

## Arquivos

- `servidor.py` — servidor multijogador (Python + aiohttp, porta 8080, WebSocket em `/ws`)
- `index.html` — o jogo completo (Three.js via CDN)
