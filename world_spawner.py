import random
import math
from panda3d.core import Vec4, Vec3
from geometry_factory import GeometryFactory


class WorldSpawner:
    @staticmethod
    def spawn_tudo(state, nivel):
        state.tamanho_arena_atual = 100 + (nivel * 25)
        num_inimigos = min(nivel, 4)

        if nivel == 1:
            state.vel_npc_base = 3.7
            state.vida_npc_base = 50
            state.taxa_tiro_npc = 0.007
            num_minas, num_rochas, num_barris = 12, 5, 3
        else:
            state.vel_npc_base = 5.0 + (nivel * 0.7)
            state.vida_npc_base = 80 + (nivel * 10)
            state.taxa_tiro_npc = 0.01 + (nivel * 0.005)
            num_minas = 12 + (nivel * 6)
            num_rochas = 5 + (nivel * 3)
            num_barris = 4

        # Oceano de alta resolução
        oceano_node = GeometryFactory.criar_oceano(state.tamanho_arena_atual)
        oceano_np = state.app.render.attachNewNode(oceano_node)
        state.oceano_np = oceano_np
        state.app.nos_fase.append(oceano_np)

        # Jogador
        player_mesh = GeometryFactory.criar_navio(Vec4(0.1, 0.5, 0.8, 1.0))
        state.player = state.app.render.attachNewNode(player_mesh)
        state.player.setPos(0, -state.tamanho_arena_atual + 40, 0)
        state.player.setScale(1.2, 1.5, 1.2)
        state.app.nos_fase.append(state.player)
        state.player_hp = 100

        # Inimigos
        for _ in range(num_inimigos):
            npc_mesh = GeometryFactory.criar_navio(Vec4(0.8, 0.2, 0.2, 1.0))
            npc_np = state.app.render.attachNewNode(npc_mesh)
            px = random.uniform(-state.tamanho_arena_atual + 40, state.tamanho_arena_atual - 40)
            py = random.uniform(10, state.tamanho_arena_atual - 40)
            npc_np.setPos(px, py, 0)
            npc_np.setH(180)
            npc_np.setScale(1.2, 1.5, 1.2)
            state.npcs.append({"node": npc_np, "hp": state.vida_npc_base})
            state.app.nos_fase.append(npc_np)

        # Rochas internas espalhadas
        for _ in range(num_rochas):
            largura = random.uniform(8.0, 16.0)
            comprimento = random.uniform(8.0, 16.0)
            altura = random.uniform(5.0, 10.0)
            rocha_node = GeometryFactory.criar_rocha(largura, comprimento, altura)
            rocha_np = state.app.render.attachNewNode(rocha_node)
            rx = random.uniform(-state.tamanho_arena_atual + 35, state.tamanho_arena_atual - 35)
            ry = random.uniform(-state.tamanho_arena_atual + 60, state.tamanho_arena_atual - 35)
            rocha_np.setPos(rx, ry, 0)
            state.app.nos_fase.append(rocha_np)
            state.rocks.append({
                "x_min": rx - (largura / 2.0), "x_max": rx + (largura / 2.0),
                "y_min": ry - (comprimento / 2.0), "y_max": ry + (comprimento / 2.0)
            })

        # --- NOVO: CONSTRUÇÃO DO PAREDÃO DE ROCHAS NOS LIMITES ---
        l = state.tamanho_arena_atual
        espessura = 6.0
        alt_parede = 15.0

        # Definições das 4 paredes limítrofes do mapa
        paredes_config = [
            (0, l, l * 2, espessura),  # Norte
            (0, -l, l * 2, espessura),  # Sul
            (-l, 0, espessura, l * 2),  # Esquerda
            (l, 0, espessura, l * 2)  # Direita
        ]
        for px, py, pw, pl in paredes_config:
            p_node = GeometryFactory.criar_rocha(pw, pl, alt_parede)
            p_np = state.app.render.attachNewNode(p_node)
            p_np.setPos(px, py, 0)
            state.app.nos_fase.append(p_np)
            state.rocks.append({
                "x_min": px - (pw / 2.0), "x_max": px + (pw / 2.0),
                "y_min": py - (pl / 2.0), "y_max": py + (pl / 2.0)
            })

        # Geração das Minas Marítimas
        for _ in range(num_minas):
            no_mina = GeometryFactory.criar_cubo(1.5, Vec4(0.9, 0.4, 0.0, 1.0))
            mina_np = state.app.render.attachNewNode(no_mina)
            mx = random.uniform(-l + 25, l - 25)
            my = random.uniform(-l + 55, l - 25)
            mina_np.setPos(mx, my, 0.5)
            state.mines.append({"node": mina_np, "radius": 1.5})
            state.app.nos_fase.append(mina_np)

        # --- NOVO: GERAÇÃO DOS BARRIS DE POWERUP DE CURA ---
        for _ in range(num_barris):
            b_node = GeometryFactory.criar_barril()
            b_np = state.app.render.attachNewNode(b_node)
            bx = random.uniform(-l + 30, l - 30)
            by = random.uniform(-l + 60, l - 30)
            b_np.setPos(bx, by, 0.2)
            state.barrels.append({"node": b_np, "radius": 1.4})
            state.app.nos_fase.append(b_np)
