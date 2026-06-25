import random
from panda3d.core import Vec4
from geometry_factory import GeometryFactory


class FaseManager:
    @staticmethod
    def obter_configuracao(nivel: int) -> dict:
        """Retorna os parâmetros de escala e dificuldade do nível escolhido."""
        tamanho_arena = 100 + (nivel * 25)
        num_inimigos = min(nivel, 4)

        if nivel == 1:
            return {
                "tamanho_arena": tamanho_arena,
                "num_inimigos": num_inimigos,
                "vel_npc": 3.7,
                "vida_npc": 50,
                "taxa_tiro_npc": 0.007,
                "num_minas": 15,
                "num_rochas": 6
            }

        return {
            "tamanho_arena": tamanho_arena,
            "num_inimigos": num_inimigos,
            "vel_npc": 5.0 + (nivel * 0.7),
            "vida_npc": 80 + (nivel * 10),
            "taxa_tiro_npc": 0.01 + (nivel * 0.005),
            "num_minas": 15 + (nivel * 8),
            "num_rochas": 6 + (nivel * 3)
        }

    @classmethod
    def construir_ambiente(cls, nivel: int, render, nos_fase, mines, rocks):
        """Gera proceduralmente o mar, as minas e as rochas indestrutíveis no cenário."""
        config = cls.obter_configuracao(nivel)
        t = config["tamanho_arena"]

        # 1) Mar Procedural
        oceano = render.attachNewNode(GeometryFactory.criar_oceano(t))
        nos_fase.append(oceano)

        # 2) Geração de Minas
        for _ in range(config["num_minas"]):
            no_mina = GeometryFactory.criar_cubo(1.5, Vec4(0.9, 0.4, 0.0, 1.0))
            mina_np = render.attachNewNode(no_mina)
            mina_np.setPos(random.uniform(-t + 20, t - 20), random.uniform(-t + 50, t - 20), 0.5)
            mines.append({"node": mina_np, "radius": 1.5})
            nos_fase.append(mina_np)

        # 3) Geração de Rochas Obstáculos
        for _ in range(config["num_rochas"]):
            largura = random.uniform(8.0, 18.0)
            comprimento = random.uniform(8.0, 18.0)
            altura = random.uniform(5.0, 12.0)

            no_rocha = GeometryFactory.criar_rocha(largura, comprimento, altura)
            rocha_np = render.attachNewNode(no_rocha)

            rx = random.uniform(-t + 30, t - 30)
            ry = random.uniform(-t + 60, t - 40)
            rocha_np.setPos(rx, ry, 0)
            nos_fase.append(rocha_np)

            rocks.append({
                "x_min": rx - (largura / 2.0), "x_max": rx + (largura / 2.0),
                "y_min": ry - (comprimento / 2.0), "y_max": ry + (comprimento / 2.0)
            })

        return config
