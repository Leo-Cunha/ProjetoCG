from panda3d.core import Vec3

class PhysicsEngine:
    @staticmethod
    def checar_colisao_esferica(pos1: Vec3, r1: float, pos2: Vec3, r2: float) -> bool:
        return (pos1 - pos2).length() < (r1 + r2)

    @staticmethod
    def verificar_colisao_com_rochas(objeto_np, rocks) -> bool:
        px, py = objeto_np.getX(), objeto_np.getY()
        for r in rocks:
            if r["x_min"] <= px <= r["x_max"] and r["y_min"] <= py <= r["y_max"]:
                return True
        return False

    @staticmethod
    def limitar_na_arena(objeto_np, limite):
        objeto_np.setX(max(-limite + 5, min(limite - 5, objeto_np.getX())))
        objeto_np.setY(max(-limite + 5, min(limite - 5, objeto_np.getY())))
