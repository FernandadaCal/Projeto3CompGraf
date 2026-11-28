import wgpu
from state import State


class RendererMSAA:
    def __init__(self, device, formato, samples):
        self.device = device
        self.formato = formato
        self.samples = samples
        self.size = None
        self.cor = None
        self.depth = None

    def ajustar(self, size):
        if self.size == size:
            return
        for textura in (self.cor, self.depth):
            if textura is not None:
                textura.destroy()
        self.size = size
        args = dict(size=(*size, 1), sample_count=self.samples,
                    usage=wgpu.TextureUsage.RENDER_ATTACHMENT)
        self.depth = self.device.create_texture(format='depth24plus', **args)
        self.cor = (self.device.create_texture(format=self.formato, **args)
                    if self.samples == 4 else None)

    def render(self, target, scene, camera):
        size = (target.width, target.height)
        self.ajustar(size)
        destino = target.create_view()
        attachment = dict(view=self.cor.create_view() if self.cor else destino,
                          clear_value=(0.12, 0.17, 0.23, 1),
                          load_op='clear', store_op='store')
        if self.cor is not None:
            attachment['resolve_target'] = destino
        encoder = self.device.create_command_encoder()
        rp = encoder.begin_render_pass(color_attachments=[attachment],
            depth_stencil_attachment=dict(view=self.depth.create_view(),
                depth_clear_value=1., depth_load_op='clear', depth_store_op='store'))
        st = State(camera, self.device, rp, size)
        scene.render(st)
        for shader in st.get_matrix_shaders():
            shader.flush_matrices()
        rp.end()
        self.device.queue.submit([encoder.finish()])
