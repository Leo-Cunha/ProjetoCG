import sys
from direct.gui.DirectGui import DirectButton, DirectLabel


class UIManager:
    def __init__(self):
        self.elementos_ui = []
        self.hud_label = None

    def limpar_interface(self):
        for elemento in self.elementos_ui:
            if elemento:
                elemento.destroy()
        self.elementos_ui.clear()
        if self.hud_label:
            self.hud_label.destroy()
            self.hud_label = None

    def criar_menu_inicial(self, callback_iniciar):
        self.limpar_interface()

        titulo = DirectLabel(text="BATALHA NAVAL 3D", scale=0.14, pos=(0, 0, 0.6), frameColor=(0, 0, 0, 0),
                             text_fg=(1, 1, 1, 1))
        subtitulo = DirectLabel(text="Selecione a Dificuldade:", scale=0.06, pos=(0, 0, 0.4), frameColor=(0, 0, 0, 0),
                                text_fg=(0.9, 0.9, 0.9, 1))
        self.elementos_ui.extend([titulo, subtitulo])

        pos_y = 0.1
        for i in range(1, 7):
            btn = DirectButton(
                text=f"Nível {i}", scale=0.07, pos=(0, 0, pos_y),
                command=callback_iniciar, extraArgs=[i],
                frameSize=(-3, 3, -0.6, 0.9), frameColor=(0.2, 0.4, 0.7, 1), text_fg=(1, 1, 1, 1)
            )
            self.elementos_ui.append(btn)
            pos_y -= 0.16

    def criar_hud(self):
        if self.hud_label:
            self.hud_label.destroy()
        self.hud_label = DirectLabel(
            text="Carregando HUD...", scale=0.055,
            pos=(-1.2, 0, 0.9), frameColor=(0, 0, 0, 0.4),
            text_fg=(1, 1, 1, 1), text_align=0
        )

    def atualizar_hud(self, hp_player, npcs_restantes, nivel, propulsao_ativa):
        if not self.hud_label:
            return
        status_motor = "TURBO" if propulsao_ativa else "NORMAL"
        self.hud_label["text"] = (
            f"NÍVEL: {nivel}\n"
            f"SEU NAVIO (HP): {hp_player}/100\n"
            f"INIMIGOS RESTANTES: {npcs_restantes}\n"
            f"MOTOR: {status_motor}"
        )

    def criar_tela_final(self, resultado, nivel_atual, callback_iniciar, callback_menu):
        self.limpar_interface()

        texto = "VITÓRIA!" if resultado == "VITORIA" else "GAME OVER!"
        cor = (0.2, 0.9, 0.2, 1) if resultado == "VITORIA" else (0.9, 0.2, 0.2, 1)

        titulo = DirectLabel(text=texto, scale=0.15, pos=(0, 0, 0.4), frameColor=(0, 0, 0, 0), text_fg=cor)
        self.elementos_ui.append(titulo)

        btn_reiniciar = DirectButton(
            text="Reiniciar Partida", scale=0.06, pos=(0, 0, 0.1),
            command=callback_iniciar, extraArgs=[nivel_atual],
            frameColor=(0.3, 0.3, 0.3, 1), text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_reiniciar)

        if resultado == "VITORIA" and nivel_atual < 6:
            btn_prox = DirectButton(
                text="Próximo Nível", scale=0.06, pos=(0, 0, -0.08),
                command=callback_iniciar, extraArgs=[nivel_atual + 1],
                frameColor=(0.2, 0.6, 0.2, 1), text_fg=(1, 1, 1, 1)
            )
            self.elementos_ui.append(btn_prox)

        btn_menu = DirectButton(
            text="Voltar ao Menu", scale=0.06, pos=(0, 0, -0.26),
            command=callback_menu, frameColor=(0.2, 0.4, 0.6, 1), text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_menu)

        btn_sair = DirectButton(
            text="Encerrar Jogo", scale=0.06, pos=(0, 0, -0.44),
            command=sys.exit, frameColor=(0.6, 0.2, 0.2, 1), text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_sair)
