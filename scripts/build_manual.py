"""Gera o manual autoral do roteador fictício Brisa R1."""

from pathlib import Path

from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

PDF = Path("docs/manual/brisa-r1.pdf")
PAGES = [
    (
        "Instalação e porta WAN",
        "Na primeira instalação, conecte o cabo que vem do modem à porta azul WAN do "
        "roteador. Ligue a fonte e aguarde dois minutos.",
        "Confira se a luz Internet ficou verde antes de conectar seus aparelhos.",
    ),
    (
        "Queda de conexão",
        "Para restabelecer a conexão após uma queda, confira o encaixe do cabo WAN nas "
        "duas pontas. Desconecte o aparelho da rede Wi-Fi e conecte novamente.",
        "Se a internet continuar fora do ar em todos os aparelhos, fale com a operadora.",
    ),
    (
        "Luz Internet em vermelho",
        "O LED Internet vermelho indica que o roteador perdeu o sinal do modem. "
        "Encaixe o cabo na porta WAN e aguarde dois minutos.",
        "Se a luz continuar vermelha, informe a cor do LED à operadora.",
    ),
    (
        "Reinício do roteador",
        "Para reiniciar o roteador sem perder as configurações, desligue-o pelo botão "
        "Liga/Desliga. Espere dez segundos e ligue-o novamente.",
        "Aguarde a luz Internet ficar verde. O reinício preserva o nome e a senha da rede.",
    ),
    (
        "Troca de senha do Wi-Fi",
        "Para alterar a senha do Wi-Fi, acesse o painel local do roteador. Em Rede sem "
        "fio, selecione Segurança, defina uma nova senha e clique em Salvar.",
        "Reconecte cada aparelho usando a nova senha. Nunca envie a senha ao suporte.",
    ),
    (
        "Nome da rede sem fio",
        "Para trocar o nome da rede, abra o painel local do roteador. Em Rede sem fio, "
        "edite o campo Nome da rede (SSID) e clique em Salvar.",
        "Procure o novo nome na lista de redes Wi-Fi e conecte novamente.",
    ),
    (
        "Sinal fraco em outro cômodo",
        "Para melhorar o alcance do Wi-Fi, coloque o roteador em um ponto alto e "
        "central da casa, longe de superfícies metálicas e paredes grossas.",
        "Teste a conexão perto do roteador e depois no cômodo onde o sinal estava fraco.",
    ),
    (
        "Acesso ao painel local",
        "Para abrir o painel de configuração, conecte-se à rede do roteador e digite "
        "no navegador o endereço indicado na etiqueta da base.",
        "Se perdeu o acesso administrativo, solicite a recuperação ao suporte da operadora.",
    ),
]


def build(path: Path = PDF):
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(path), pagesize=(550, 370), invariant=1, pageCompression=1)
    canvas.setTitle("Brisa R1 | Manual do roteador")
    canvas.setAuthor("Copiloto de suporte")
    for page, (title, instruction, check) in enumerate(PAGES, 1):
        canvas.setFillColorRGB(0.035, 0.10, 0.22)
        canvas.rect(0, 264, 550, 106, fill=1, stroke=0)
        canvas.setFillColorRGB(0.99, 0.79, 0.22)
        canvas.setFont("Helvetica-Bold", 11)
        canvas.drawString(32, 338, "BRISA R1   /   GUIA DO ROTEADOR")
        canvas.setStrokeColorRGB(0.24, 0.92, 0.72)
        canvas.setLineWidth(3)
        for r in [10, 19, 28]:
            canvas.arc(492 - r, 297 - r, 492 + r, 297 + r, 45, 90)
        canvas.setFillColorRGB(0.24, 0.92, 0.72)
        canvas.circle(492, 297, 3, stroke=0, fill=1)
        canvas.setFillColorRGB(1, 1, 1)
        canvas.setFont("Helvetica-Bold", 26)
        canvas.drawString(32, 292, title)
        canvas.setFillColorRGB(0.09, 0.19, 0.34)
        canvas.setFont("Helvetica", 16)
        for i, line in enumerate(simpleSplit(instruction, "Helvetica", 16, 486)):
            canvas.drawString(32, 221 - 23 * i, line)
        canvas.setFillColorRGB(0.91, 0.97, 0.96)
        canvas.roundRect(32, 56, 486, 78, 8, stroke=0, fill=1)
        canvas.setFillColorRGB(0.01, 0.34, 0.30)
        canvas.setFont("Helvetica-Bold", 14)
        for i, line in enumerate(simpleSplit(check, "Helvetica-Bold", 14, 452)):
            canvas.drawString(49, 102 - 20 * i, line)
        canvas.setFillColorRGB(0.25, 0.36, 0.47)
        canvas.setFont("Helvetica-Bold", 10)
        canvas.drawString(32, 24, "COPILOTO DE SUPORTE    /    MODELO FICTÍCIO    /    V1")
        canvas.drawRightString(518, 24, f"{page:02}   /   {len(PAGES):02}")
        canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    build()
