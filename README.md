# Projeto 3 - Sala de brinquedos

INF1761 — Computação Gráfica, PUC-Rio

Fernanda Figueiredo e Fernanda Auler

O projeto consiste em uma cena tridimensional que representa uma sala de brinquedos, utilizando iluminação pontual, amostragem múltipla (MSAA), animação de uma luminária articulada e simulação física de uma piscina de bolas na CPU.

## Executar

Python 3.11+ e computador com suporte a WebGPU via wgpu-native. No terminal, na pasta do projeto:

```sh
python -m venv .venv
```

Ativação do ambiente virtual:

- Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
- Linux/macOS: `source .venv/bin/activate`

Instalação das dependências:

```sh
python -m pip install -r requirements.txt
```

Execução:

```sh
python python/main.py
```

Caso necessário, utilize `python3` no lugar de `python`.

### Execução alternativa no Windows

Caso ocorra um problema na inicialização gráfica no Windows, execute:

```powershell
.\executar_windows.bat
```

Esse arquivo seleciona o backend Direct3D 12 antes de iniciar a aplicação, mantendo o uso da API WebGPU.

Não é necessário instalar nenhum motor gráfico. O código utiliza as classes Python, os shaders e as malhas disponibilizados pelo professor.

## Controles

| Controle | Ação |
|---|---|
| Arrastar mouse | Girar câmera (arcball) |
| Roda do mouse | Zoom por abertura da câmera |
| C | Restaurar câmera |
| D | Salto com giro completo da luminária |
| B | Agitar bolas |
| R | Reiniciar piscina |
| P | Pausar/retomar as animações |
| M | Alternar MSAA 1x/4x |
| T | Registrar 300 quadros em desempenho.csv |
| Q | Sair |

## Arquivos implementados

- `python/main.py`: montagem da cena, interação, atualização e medições.
- `python/piscina.py`: Verlet e relaxação sequencial de colisões na CPU.
- `python/danca.py`: salto vertical com giro de 360 graus, com interpoladores do professor.
- `python/renderer_msaa.py`: alvos de cor/profundidade e resolve de MSAA.
- `python/luxor/luxor.py`: somente ajuste dos caminhos para as malhas.
- `python/test_projeto.py`: testes independentes do dispositivo gráfico.

Os demais módulos, shaders e malhas são material-base do professor, mantidos como fornecidos. 

## Pontuação prevista

Cena base com luz pontual e MSAA: 5,0; luminária: 2,5; piscina CPU: 2,5. Total: 10,0.

## Testes

Para executar os testes da simulação física e da animação da luminária:

```sh
cd python
python -m unittest -v test_projeto
```

## Análise de desempenho

A tecla `T` permite coletar informações de desempenho durante 300 quadros. Os resultados são armazenados no arquivo `desempenho.csv`, contendo:

- `frame_ms`: intervalo entre quadros;
- `update_ms`: tempo de atualização da simulação física e da animação;
- `render_cpu_ms`: tempo de preparação e submissão dos comandos de renderização pela CPU.

Essas medições permitem comparar o desempenho da aplicação com e sem amostragem múltipla.
