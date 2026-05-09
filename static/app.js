pdfjsLib.GlobalWorkerOptions.workerSrc = "/static/pdf.worker.min.js";

//  Upload
async function enviarArquivo() {
    const input = document.getElementById("myfile");
    const status = document.getElementById("status");

    if (!input.files.length) {
        setStatus("Selecione um arquivo PDF.", "erro");
        return;
    }

    setStatus("Enviando...", "enviando");
    limparVisualizador();

    const formData = new FormData();
    formData.append("arquivo", input.files[0]);

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();

        if (!response.ok) {
            setStatus(`Erro: ${data.detail}`, "erro");
            return;
        }

        setStatus(`Arquivo enviado — renderizando...`, "enviando");

        const nomeArquivo = data.caminho_do_arquivo.split("/").pop();
        await renderizarPdf(nomeArquivo);

    } catch (e) {
        setStatus("Erro ao conectar com o servidor.", "erro");
    }
}

//  Renderização
async function renderizarPdf(nomeArquivo) {
    const urlPdf = `/arquivos/${nomeArquivo}`;

    try {
        const pdfDoc = await pdfjsLib.getDocument(urlPdf).promise;
        const total = pdfDoc.numPages;

        setStatus(`✓ ${nomeArquivo}`, "sucesso");
        mostrarHeaderVisualizador(`${nomeArquivo} — ${total} página(s)`);

        for (let numeroPagina = 1; numeroPagina <= total; numeroPagina++) {
            const pagina = await pdfDoc.getPage(numeroPagina);
            const viewport = pagina.getViewport({ scale: 1.5 });

            const canvas = document.createElement("canvas");
            canvas.className = "pagina-pdf";
            canvas.width = viewport.width;
            canvas.height = viewport.height;
            canvas.style.animationDelay = `${(numeroPagina - 1) * 60}ms`;

            document.getElementById("visualizador").appendChild(canvas);

            await pagina.render({
                canvasContext: canvas.getContext("2d"),
                viewport,
            }).promise;
        }

    } catch (e) {
        setStatus(`Erro ao renderizar o PDF: ${e.message}`, "erro");
    }
}

//  Utilitários
function setStatus(mensagem, tipo = "") {
    const el = document.getElementById("status");
    el.textContent = mensagem;
    el.className = tipo;
}

function mostrarHeaderVisualizador(info) {
    const header = document.getElementById("visualizador-header");
    document.getElementById("visualizador-info").textContent = info;
    header.classList.add("visivel");
}

function limparVisualizador() {
    document.getElementById("visualizador").innerHTML = "";
    document.getElementById("visualizador-header").classList.remove("visivel");
}