import sys


class InputManager:
    def __init__(self, base_app):
        """
        Gerencia o mapeamento de teclado e eventos de entrada.
        :param base_app: Instância principal do jogo (ShowBase) para registrar os eventos.
        """
        self.app = base_app

        # Dicionário que armazena o estado atual de cada tecla (1 para pressionada, 0 para solta)
        self.keys = {
            "arrow_left": 0,
            "arrow_right": 0,
            "arrow_up": 0,
            "arrow_down": 0,
            "space": 0,
            "shift": 0
        }

        # Estados disponíveis para a câmera do jogo
        self.modos_camera = ["3a_pessoa", "1a_pessoa", "isometrica"]
        self.camera_atual_index = 0

        self.configurar_mapeamento()

    def configurar_mapeamento(self):
        """Registra os escutadores de eventos do teclado no Panda3D."""
        teclas_movimento = ["arrow_left", "arrow_right", "arrow_up", "arrow_down", "space", "shift"]

        for key in teclas_movimento:
            # Evento disparado ao pressionar a tecla
            self.app.accept(key, self._definir_estado_tecla, [key, 1])
            # Evento disparado ao soltar a tecla (-up)
            self.app.accept(f"{key}-up", self._definir_estado_tecla, [key, 0])

        # Tecla 'c' alterna o modo de câmera instantaneamente
        self.app.accept("c", self._alternar_modo_camera)

        # Tecla 'escape' fecha a aplicação de forma segura
        self.app.accept("escape", sys.exit)

    def _definir_estado_tecla(self, key, valor):
        """Atualiza internamente se a tecla está ativa ou inativa."""
        self.keys[key] = valor

    def _alternar_modo_camera(self):
        """Rotaciona o índice para trocar o tipo de câmera ativa durante a gameplay."""
        if hasattr(self.app, "estado_jogo") and self.app.estado_jogo == "JOGANDO":
            self.camera_atual_index = (self.camera_atual_index + 1) % len(self.modos_camera)
            modo = self.obter_camera_atual()
            print(f"[CÂMERA] Modo de visão alterado para: {modo.upper()}")

    def obter_camera_atual(self) -> str:
        """Retorna uma string com o nome do modo de câmera ativo."""
        return self.modos_camera[self.camera_atual_index]

    def resetar_estados(self):
        """Zera o estado das teclas, útil para transições de menus e novas fases."""
        for key in self.keys:
            self.keys[key] = 0
