import math
import random


class EnemyAI:
    @staticmethod
    def processar_npcs(state, dt):
        """Calcula a rotação trigonométrica e move os inimigos até o jogador."""
        for npc in state.npcs:
            no_npc = npc["node"]
            delta_x = state.player.getX() - no_npc.getX()
            delta_y = state.player.getY() - no_npc.getY()
            dist = math.sqrt(delta_x ** 2 + delta_y ** 2)

            # Rotaciona a proa perfeitamente na direção do alvo
            if dist > 1.0:
                angulo_deg = math.degrees(math.atan2(delta_y, delta_x))
                no_npc.setH(angulo_deg - 90.0)

            # Translação na direção do jogador se estiver fora do raio de parada
            if dist > 10.0:
                no_npc.setY(no_npc, state.vel_npc_base * dt)

            # Dispara de forma randômica respeitando a taxa de tiro do nível
            if dist < 45.0 and random.random() < state.taxa_tiro_npc:
                state.disparar_projetil(no_npc, "npc")
