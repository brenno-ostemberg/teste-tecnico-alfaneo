pdfjsLib.GlobalWorkerOptions.workerSrc = "/static/pdf.worker.min.js";

async function enviarArquivo() {
    const input = document.getElementById("myfile");
    const status = document.getElementById("status");

    if (!input.files.length) {
        status.textContent = "Selecione um arquivo PDF.";
        return;
    }

    status.textContent = "Enviando...";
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
            status.textContent = `Erro: ${data.detail}`;
            return;
        }

        status.textContent = `Sucesso: ${data.caminho_do_arquivo}`;

        const nomeArquivo = data.caminho_do_arquivo.split("/").pop();
        await renderizarPdf(nomeArquivo);

    } catch (e) {
        status.textContent = "Erro ao conectar com o servidor.";
    }
}

async function renderizarPdf(nomeArquivo) {
    const status = document.getElementById("status");
    const visualizador = document.getElementById("visualizador");
    const urlPdf = `/arquivos/${nomeArquivo}`;

    try {
        const pdfDoc = await pdfjsLib.getDocument(urlPdf).promise;

        status.textContent += ` — ${pdfDoc.numPages} página(s)`;

        for (let numeroPagina = 1; numeroPagina <= pdfDoc.numPages; numeroPagina++) {
            const pagina = await pdfDoc.getPage(numeroPagina);
            const viewport = pagina.getViewport({ scale: 1.5 });

            const canvas = document.createElement("canvas");
            canvas.className = "pagina-pdf";
            canvas.width = viewport.width;
            canvas.height = viewport.height;
            visualizador.appendChild(canvas);

            await pagina.render({
                canvasContext: canvas.getContext("2d"),
                viewport,
            }).promise;
        }

    } catch (e) {
        status.textContent = `Erro ao renderizar o PDF: ${e.message}`;
    }
}

function limparVisualizador() {
    document.getElementById("visualizador").innerHTML = "";
}