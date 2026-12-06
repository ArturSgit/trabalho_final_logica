"""Interface web para mostrar o sudoku, mostra toda a visualização dele em uma pagina web básica, em busca desse ponto a mais pela interface Alexandre"""
"""Feito por Artur, Alice e Jean"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import webbrowser

from resolucao_sudoku_sat import resolver_sudoku

HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Jogo Sudoku</title>
  <style>
    body { font-family: sans-serif; text-align: center; margin-top: 30px; }
    table { margin: 20px auto; border-collapse: collapse; border: 2px solid #000; }
    td { border: 1px solid #999; padding: 0; }
    td:nth-child(3n) { border-right: 2px solid #000; }
    tr:nth-child(3n) td { border-bottom: 2px solid #000; }
    input { width: 38px; height: 38px; text-align: center; font-size: 18px; border: none; }
    button { padding: 8px 14px; font-size: 15px; margin: 5px; cursor: pointer; }
  </style>
</head>
<body>
  <h2>Sudoku</h2>
  <h4>Feito por: Artur, Alice e Jean</h4>
  <table id="grid"></table>
  <button onclick="resolver()">Resolver</button>
  <button onclick="limpar()">Limpar</button>
  <p id="msg"></p>

  <script>
    const exemplo = [
      [5,3,0,0,7,0,0,0,0],
      [6,0,0,1,9,5,0,0,0],
      [0,9,8,0,0,0,0,6,0],
      [8,0,0,0,6,0,0,0,3],
      [4,0,0,8,0,3,0,0,1],
      [7,0,0,0,2,0,0,0,6],
      [0,6,0,0,0,0,2,8,0],
      [0,0,0,4,1,9,0,0,5],
      [0,0,0,0,8,0,0,7,9]
    ];

    const grid = document.getElementById("grid");
    const cells = [];

    for (let i = 0; i < 9; i++) {
      const tr = document.createElement("tr");
      cells[i] = [];
      for (let j = 0; j < 9; j++) {
        const td = document.createElement("td");
        const inp = document.createElement("input");
        inp.maxLength = 1;
        inp.value = exemplo[i][j] || "";
        td.appendChild(inp);
        tr.appendChild(td);
        cells[i][j] = inp;
      }
      grid.appendChild(tr);
    }

    function limpar() {
      document.getElementById("msg").textContent = "";
      cells.flat().forEach(c => { c.value = ""; c.style.color = "#000"; });
    }

    async function resolver() {
      const tabuleiro = cells.map(row => row.map(c => parseInt(c.value) || 0));
      const res = await fetch("/solve", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({tabuleiro})
      });
      const {solucao} = await res.json();

      if (!solucao) {
        document.getElementById("msg").textContent = "Sem solução!";
        return;
      }

      for (let i = 0; i < 9; i++) {
        for (let j = 0; j < 9; j++) {
          if (tabuleiro[i][j] === 0) {
            cells[i][j].value = solucao[i][j];
            cells[i][j].style.color = "blue";
          }
        }
      }
      document.getElementById("msg").textContent = "Resolvido!";
    }
  </script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def do_POST(self):
        if self.path != "/solve":
            self.send_error(404)
            return
        size = int(self.headers.get("Content-Length", 0))
        dados = json.loads(self.rfile.read(size))
        solucao = resolver_sudoku(dados["tabuleiro"])
        resposta = json.dumps({"solucao": solucao}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(resposta)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("Rodando localmente em http://127.0.0.1:8000 (Ctrl+C para sair)")
    webbrowser.open("http://127.0.0.1:8000")
    server.serve_forever()
