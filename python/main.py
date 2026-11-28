from pathlib import Path
from time import perf_counter
import csv
import os
import wgpu
from rendercanvas.glfw import RenderCanvas, loop
import graphics_math as gm
from camera3d import Camera3D
from pointlight import PointLight
from shader import Shader
from pipeline import Pipeline
from phongmaterial import PhongMaterial
from transform import Transform
from node import Node
from scene import Scene
from cube import Cube
from sphere import Sphere
from luxor.luxor import Luxor
from piscina import Piscina
from danca import Danca
from renderer_msaa import RendererMSAA


os.environ["WGPU_BACKEND_TYPE"] = "D3D12"


class App:
    def __init__(self):
        self.canvas = RenderCanvas(size=(1000, 720), title='Projeto 3 - Sala de brinquedos',
                                   update_mode='continuous', max_fps=60)
        self.device = wgpu.gpu.request_adapter_sync().request_device_sync()
        self.context = self.canvas.get_context('wgpu')
        formato = self.context.get_preferred_format(self.device.adapter)
        self.context.configure(device=self.device, format=formato)
        self.camera = Camera3D(6, 5.5, 8.5)
        self.camera.set_center(0, 0.8, 0)
        self.arcball = self.camera.create_arcball()
        self.arcball.attach(self.canvas)
        luz = PointLight(-3, 7, 5)
        luz.set_ambient(0.32, 0.32, 0.32)
        luz.set_diffuse(0.8, 0.8, 0.8)
        luz.set_specular(0.35, 0.35, 0.35)
        caminho = Path(__file__).resolve().parents[1] / 'shaders/ilum_frag/lit.wgsl'
        self.shader = Shader(self.device, str(caminho), light=luz, space='camera')
        self.shader.set_vertex_buffers([
            {'array_stride': 12, 'step_mode': 'vertex',
             'attributes': [{'format': 'float32x3', 'offset': 0, 'var_name': nome}]}
            for nome in ('coord', 'normal')])
        self.pipelines = {n: Pipeline(self.shader, formato, multisample={'count': n})
                          for n in (1, 4)}
        self.renderers = {n: RendererMSAA(self.device, formato, n) for n in (1, 4)}
        self.samples = 4
        self.root = Node(self.pipelines[4])
        self.scene = Scene(self.root)
        self.cubo = Cube(self.device)
        self.esfera = Sphere(self.device, 24, 32)
        piso = self.material(0.46, 0.42, 0.35)
        azul = self.material(0.04, 0.42, 0.52)
        creme = self.material(0.8, 0.65, 0.36)
        cores = [self.material(*c) for c in [(0.9, 0.16, 0.1), (0.95, 0.65, 0.06),
                 (0.05, 0.42, 0.85), (0.15, 0.68, 0.32), (0.65, 0.18, 0.55)]]
        self.objeto(self.root, self.cubo, piso, (0, -0.2, 0), (9, .2, 7))
        # Piscina: as paredes visiveis correspondem aos limites da fisica.
        pool = Transform()
        pool.translate(-1.8, 0.12, 0)
        caixa = Node(trf=pool)
        self.root.add_node(caixa)
        self.objeto(caixa, self.cubo, azul, (0, -.12, 0), (3.34, .12, 3.34))
        for sinal in (-1, 1):
            self.objeto(caixa, self.cubo, azul, (sinal*1.61, 0, 0), (.12, .48, 3.34))
            self.objeto(caixa, self.cubo, azul, (0, 0, sinal*1.61), (3.1, .48, .12))
        self.piscina = Piscina()
        self.bolas = [self.objeto(caixa, self.esfera, cores[i % len(cores)], (0,0,0),
                     (self.piscina.raio,)*3) for i in range(self.piscina.n)]
        self.objeto(self.root, self.cubo, creme, (2.1, 0, 0), (2.8, .25, 2.8))
        suporte = Transform()
        suporte.translate(2.1, .25, 0)
        suporte.scale(.035, .035, .035)
        self.luxor = Luxor(self.device)
        for mat in self.luxor.get_materials():
            self.shader.add_material(mat)
        self.root.add_node(Node(trf=suporte, nodes=[self.luxor.get_node()]))
        self.danca = Danca(self.luxor.get_engine())
        self.pausado = False
        self.ultimo = perf_counter()
        self.medidas = []
        self.capturando = False
        self.canvas.add_event_handler(self.tecla, 'key_down')
        self.canvas.add_event_handler(self.zoom, 'wheel')
        self.canvas.request_draw(self.draw)
        print('Mouse: girar | scroll: zoom | D: danca | B: agitar | R: reset bolas')
        print('M: MSAA | P: pausa | C: camera inicial | T: medir 300 quadros | Q: sair')

    def material(self, r, g, b):
        mat = PhongMaterial(r, g, b)
        self.shader.add_material(mat)
        return mat

    def objeto(self, pai, shape, mat, pos, escala):
        trf = Transform()
        trf.translate(*pos)
        trf.scale(*escala)
        pai.add_node(Node(trf=trf, apps=[mat], shps=[shape]))
        return trf

    def zoom(self, event):
        self.camera.set_angle(max(20, min(75, self.camera.get_angle() + event['dy'] * .025)))

    def tecla(self, event):
        k = event['key'].lower()
        if k == 'q': self.canvas.close()
        elif k == 'd': self.danca.iniciar()
        elif k == 'b': self.piscina.agitar()
        elif k == 'r': self.piscina.reset()
        elif k == 'p': self.pausado = not self.pausado
        elif k == 'c':
            self.arcball.mat = gm.mat4(1)
            self.camera.set_angle(45)
        elif k == 'm':
            self.samples = 1 if self.samples == 4 else 4
            self.root.set_pipeline(self.pipelines[self.samples])
            print('Amostras:', self.samples)
        elif k == 't':
            self.medidas = []
            self.capturando = True
            print('Medindo 300 quadros...')

    def draw(self):
        inicio = perf_counter()
        dt = inicio - self.ultimo
        self.ultimo = inicio
        if not self.pausado:
            self.piscina.update(dt)
            self.danca.update(min(dt, .05))
        fisica = perf_counter()
        for trf, pos in zip(self.bolas, self.piscina.pos):
            trf.load_identity()
            trf.translate(*pos)
            trf.scale(*((self.piscina.raio,)*3))
        self.renderers[self.samples].render(self.context.get_current_texture(), self.scene, self.camera)
        fim = perf_counter()
        if self.capturando:
            self.medidas.append([self.samples, int(self.pausado), dt*1000,
                                 (fisica-inicio)*1000, (fim-fisica)*1000])
            if len(self.medidas) == 300:
                arquivo = Path(__file__).resolve().parents[1] / 'desempenho.csv'
                novo = not arquivo.exists()
                with arquivo.open('a', newline='') as f:
                    w = csv.writer(f)
                    if novo: w.writerow(['samples','pausado','frame_ms','update_ms','render_cpu_ms'])
                    w.writerows(self.medidas)
                self.capturando = False
                print('Medidas gravadas em', arquivo)


if __name__ == '__main__':
    app = App()
    loop.run()
