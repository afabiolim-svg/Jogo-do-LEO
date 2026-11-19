#!/usr/bin/env python3
"""Léo na Floresta - jogo de sobrevivência em texto (Python 3.8+).
Rode com:  python leo_na_floresta.py
"""
import random
import time


def limitar(v):
    return max(0, min(100, v))


class Leo:
    def __init__(self):
        self.dia = 1
        self.fome = 70
        self.sede = 70
        self.energia = 70
        self.calor = 70
        self.inv = {"lenha": 0, "fruta": 0, "agua": 0, "fibra": 0}
        self.fogueira = False
        self.abrigo = False
        self.lanca = False

    def gastar(self, fome=0, sede=0, energia=0, calor=0):
        self.fome = limitar(self.fome - fome)
        self.sede = limitar(self.sede - sede)
        self.energia = limitar(self.energia - energia)
        self.calor = limitar(self.calor - calor)

    def vivo(self):
        return self.fome > 0 and self.sede > 0 and self.calor > 0


def barra(valor):
    cheio = valor // 10
    return "█" * cheio + "░" * (10 - cheio)


def status(l):
    print("\n" + "=" * 40)
    extras = " ".join(
        s for s, ativo in (("🔥", l.fogueira), ("⛺", l.abrigo), ("🪓", l.lanca)) if ativo
    )
    print(f"DIA {l.dia}  {extras}")
    print(f"Fome    {barra(l.fome)} {l.fome}")
    print(f"Sede    {barra(l.sede)} {l.sede}")
    print(f"Energia {barra(l.energia)} {l.energia}")
    print(f"Calor   {barra(l.calor)} {l.calor}")
    i = l.inv
    print(f"Mochila: lenha {i['lenha']} | fruta {i['fruta']} | "
          f"água {i['agua']} | fibra {i['fibra']}")
    print("=" * 40)


def explorar(l):
    l.gastar(6, 6, 12)
    r = random.randint(0, 4)
    if r == 0:
        l.inv["fruta"] += 2
        print("Léo achou um pé de goiaba! +2 frutas.")
    elif r == 1:
        l.inv["lenha"] += 2
        print("Galhos secos por toda parte. +2 lenhas.")
    elif r == 2:
        l.inv["fibra"] += 2
        print("Cipós fortes e folhas largas. +2 fibras.")
    elif r == 3:
        l.fome = limitar(l.fome - 12)
        print("Uma planta coça que é uma loucura. -12 de fome (o susto gasta energia).")
    else:
        print("Nada de útil, só grilos e pés cansados.")


def buscar_agua(l):
    l.gastar(5, 0, 10)
    l.inv["agua"] += 2
    print("Léo enche o chapéu de água (sim, funciona). +2 águas.")


def comer(l):
    if l.inv["fruta"] < 1:
        print("Sem frutas na mochila.")
        return
    l.inv["fruta"] -= 1
    l.fome = limitar(l.fome + 25)
    print("Docinha! A fome diminui.")


def beber(l):
    if l.inv["agua"] < 1:
        print("Sem água na mochila.")
        return
    l.inv["agua"] -= 1
    l.sede = limitar(l.sede + 30)
    print("Gelada e salvadora.")


def fazer_fogueira(l):
    if l.fogueira:
        print("A fogueira já está acesa.")
    elif l.inv["lenha"] < 3:
        print("Precisa de 3 lenhas.")
    else:
        l.inv["lenha"] -= 3
        l.fogueira = True
        print("Fagulhas! A fogueira acende e afasta o frio e os bichos.")


def montar_abrigo(l):
    if l.abrigo:
        print("O abrigo já está de pé.")
    elif l.inv["fibra"] < 4 or l.inv["lenha"] < 2:
        print("Precisa de 4 fibras e 2 lenhas.")
    else:
        l.inv["fibra"] -= 4
        l.inv["lenha"] -= 2
        l.abrigo = True
        print("Um abrigo de galhos e folhas. Dormir fica bem melhor.")


def fazer_lanca(l):
    if l.lanca:
        print("Você já tem a lança.")
    elif l.inv["lenha"] < 2 or l.inv["fibra"] < 2:
        print("Precisa de 2 lenhas e 2 fibras.")
    else:
        l.inv["lenha"] -= 2
        l.inv["fibra"] -= 2
        l.lanca = True
        print("Léo agora pode pescar!")


def pescar(l):
    if not l.lanca:
        print("Precisa fazer a lança antes.")
        return
    l.gastar(0, 5, 12)
    if random.random() < 0.67:
        l.fome = limitar(l.fome + 35)
        print("Peixe pego! Assou na brasa e matou a fome.")
    else:
        print("O peixe riu da cara do Léo e foi embora.")


def dormir(l):
    frio = (0 if l.fogueira else 18) + (0 if l.abrigo else 12)
    l.calor = limitar(l.calor - frio)
    l.energia = limitar(l.energia + (55 if l.abrigo else 35))
    l.gastar(15, 15)
    l.dia += 1
    if random.random() < 0.5:
        l.fogueira = False
    print("A noite passa...")
    print(random.choice([
        "Uma coruja observa de longe.",
        "Chuva fina cai na madrugada.",
        "Léo ouve um uivo distante.",
        "Amanhece com neblina bonita.",
    ]))
    if not l.fogueira:
        print("A fogueira se apagou durante a noite.")


def seguir_rio(l):
    if l.dia < 3:
        print("Ainda é cedo. Léo precisa conhecer melhor a mata (dia 3+).")
        return False
    if l.energia < 30:
        print("Léo está cansado demais para a travessia.")
        return False
    l.gastar(15, 15, 30, 5)
    if l.dia >= 4 or (l.lanca and l.abrigo):
        print("\nO rio abre numa clareira e Léo vê as luzes da vila!")
        return True
    print("O rio se perdeu num pântano. Volte e se prepare melhor.")
    return False


INTRO = (
    "Léo foi explorar a mata com o mapa do tio e soltou a mão do guia.\n"
    "O sol está caindo, o mapa voou no rio e só restam o chapéu roxo e a coragem.\n"
    "Em algum lugar, existe um rio que leva até a vila. Sobreviva e ache o caminho!"
)

MENU = """
1) Explorar a mata        6) Montar abrigo
2) Buscar água            7) Fazer lança
3) Comer fruta            8) Pescar
4) Beber água             9) Dormir
5) Fazer fogueira         0) Seguir o rio (dia 3+)
"""


def main():
    random.seed()
    l = Leo()
    print("\n🌲 LÉO NA FLORESTA 🌲\n")
    print(INTRO)
    acoes = {
        "1": explorar, "2": buscar_agua, "3": comer, "4": beber, "5": fazer_fogueira,
        "6": montar_abrigo, "7": fazer_lanca, "8": pescar, "9": dormir,
    }
    while True:
        status(l)
        print(MENU)
        op = input("Escolha: ").strip()
        print()
        if op == "0":
            if seguir_rio(l):
                print("🏆 FIM: Léo voltou para casa com uma história incrível.")
                break
        elif op in acoes:
            acoes[op](l)
        else:
            print("Opção inválida.")
            continue
        if l.energia == 0:
            l.fome = limitar(l.fome - 10)
            print("Léo está exausto! A fome aperta mais.")
        if not l.vivo():
            status(l)
            print("💀 Léo não aguentou. Fim de jogo.")
            break
        time.sleep(0.4)


if __name__ == "__main__":
    main()