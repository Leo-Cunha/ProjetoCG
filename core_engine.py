from panda3d.core import WindowProperties, AmbientLight, DirectionalLight, Vec4, Vec3
from direct.showbase.ShowBase import ShowBase
import math


class CoreEngine(ShowBase):
    def __init__(self):
        super().__init__(self)
        self.configurar_janela()
        self.render.set_shader_auto()  # Ativa o gerador automático de Shaders pixel/vertex
        self.configurar_iluminacao_base()

    def configurar_janela(self):
        props = WindowProperties()
        props.setTitle("Batalha Naval Realista - Soft Shadows")
        props.setSize(1024, 768)
        self.win.requestProperties(props)
        self.camLens.setFov(60)

    def configurar_iluminacao_base(self):
        self.alight = AmbientLight('ambient_base')
        self.alight.setColor(Vec4(0.2, 0.2, 0.24, 1.0))  # Leve tom azulado realista
        self.alnp = self.render.attachNewNode(self.alight)
        self.render.set_light(self.alnp)

        self.dlight = DirectionalLight('sun_base')
        self.dlight.setColor(Vec4(0.85, 0.85, 0.8, 1.0))  # Sol diurno suave

        # Ativa sombras suaves no Sol diurno
        self.dlight.set_shadow_caster(True, 2048, 2048)  # Resolução maior reduz serrilhados
        self.dlight.get_lens().set_film_size(250, 250)  # Área de cobertura da projeção
        self.dlight.get_lens().set_near_far(10, 150)

        self.dlnp = self.render.attachNewNode(self.dlight)
        self.dlnp.setPos(40, -40, 80)
        self.dlnp.lookAt(0, 0, 0)
        self.render.set_light(self.dlnp)

    def atualizar_camera_terceira_pessoa(self, alvo_np):
        pos_alvo = alvo_np.getPos()
        rot_alvo = alvo_np.getH()
        rad = math.radians(rot_alvo)
        cam_x = pos_alvo.getX() + math.sin(rad) * 28.0
        cam_y = pos_alvo.getY() - math.cos(rad) * 28.0
        cam_z = pos_alvo.getZ() + 12.0
        self.camera.setPos(cam_x, cam_y, cam_z)
        foco_olhar = pos_alvo + Vec3(-math.sin(rad) * 5, math.cos(rad) * 5, 2)
        self.camera.lookAt(foco_olhar)

    def atualizar_camera_primeira_pessoa(self, alvo_np):
        pos_alvo = alvo_np.getPos()
        rot_alvo = alvo_np.getH()
        rad = math.radians(rot_alvo)
        cam_x = pos_alvo.getX() - math.sin(rad) * 1.5
        cam_y = pos_alvo.getY() + math.cos(rad) * 1.5
        cam_z = pos_alvo.getZ() + 3.0
        self.camera.setPos(cam_x, cam_y, cam_z)
        mira_x = cam_x - math.sin(rad) * 30.0
        mira_y = cam_y + math.cos(rad) * 30.0
        mira_z = cam_z - 0.5
        self.camera.lookAt(Vec3(mira_x, mira_y, mira_z))

    def atualizar_camera_isometrica(self, alvo_np):
        self.camera.setPos(alvo_np.getPos() + Vec3(-25, -25, 30))
        self.camera.lookAt(alvo_np.getPos())
