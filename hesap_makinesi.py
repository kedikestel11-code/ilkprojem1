"""Gelişmiş komut satırı hesap makinesi (Rich TUI)."""
from __future__ import annotations

import ast
import math
import operator as op
import re
from collections.abc import Callable

from rich.align import Align
from rich.box import ROUNDED
from rich.console import Console, Group
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text

BINARY_OPS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
}

UNARY_OPS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: op.pos,
    ast.USub: op.neg,
}

FUNCTIONS: dict[str, Callable[..., float]] = {
    "sqrt": math.sqrt,
    "karekok": math.sqrt,
    "kök": math.sqrt,
    "yüzde": lambda x: x / 100.0,
    "yuzde": lambda x: x / 100.0,
    "pow": op.pow,
    "üs": op.pow,
    "us": op.pow,
    "abs": abs,
}

CONSTANTS: dict[str, float] = {
    "pi": math.pi,
    "π": math.pi,
    "e": math.e,
}


def _onbinle(ifade: str) -> str:
    ifade = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", ifade)
    ifade = re.sub(r"\)%", r")/100", ifade)
    return ifade


class _GüvenliHesaplayıcı(ast.NodeVisitor):
    def __init__(self, değişkenler: dict[str, float]) -> None:
        self.değişkenler = değişkenler

    def visit_Expression(self, node: ast.Expression) -> float:
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant) -> float:
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        raise ValueError("Geçersiz sabit değer")

    def visit_Name(self, node: ast.Name) -> float:
        ad = node.id
        if ad in self.değişkenler:
            return float(self.değişkenler[ad])
        if ad in CONSTANTS:
            return float(CONSTANTS[ad])
        raise ValueError(f"Bilinmeyen değişken veya sabit: {ad}")

    def visit_BinOp(self, node: ast.BinOp) -> float:
        sol = self.visit(node.left)
        sağ = self.visit(node.right)
        işlem = BINARY_OPS.get(type(node.op))
        if işlem is None:
            raise ValueError("Desteklenmeyen ikili işleç")
        return işlem(sol, sağ)

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float:
        operand = self.visit(node.operand)
        işlem = UNARY_OPS.get(type(node.op))
        if işlem is None:
            raise ValueError("Desteklenmeyen tekli işleç")
        return işlem(operand)

    def visit_Call(self, node: ast.Call) -> float:
        if not isinstance(node.func, ast.Name):
            raise ValueError("Yalnızca basit fonksiyon çağrısı desteklenir")
        ad = node.func.id
        if ad not in FUNCTIONS:
            raise ValueError(f"Bilinmeyen fonksiyon: {ad}")
        if node.keywords:
            raise ValueError("Anahtar kelime argümanı desteklenmez")
        args = [self.visit(a) for a in node.args]
        return float(FUNCTIONS[ad](*args))

    def generic_visit(self, node: ast.AST) -> float:  # type: ignore[override]
        raise ValueError(f"Desteklenmeyen ifade öğesi: {type(node).__name__}")


def değerlendir(ifade: str, değişkenler: dict[str, float]) -> float:
    temiz = _onbinle(ifade.strip())
    ağaç = ast.parse(temiz, mode="eval")
    hesaplayıcı = _GüvenliHesaplayıcı(değişkenler)
    return hesaplayıcı.visit(ağaç)


def _format_sonuç(değer: float) -> str:
    if math.isinf(değer) or math.isnan(değer):
        return str(değer)
    if değer.is_integer():
        return str(int(değer))
    return f"{değer:g}"


class HesapMakinesiApp:
    def __init__(self) -> None:
        self.console = Console()
        self.değişkenler: dict[str, float] = {"ans": 0.0}
        self.geçmiş: list[tuple[str, str]] = []

    def başlık_paneli(self) -> Panel:
        metin = Text()
        metin.append("🧮  Gelişmiş Hesap Makinesi\n", style="bold magenta")
        metin.append("Tek satırlık ifadeler: (12 + 8) * 3, 2 ** 10, sqrt(16), yüzde(50)\n", style="cyan")
        metin.append("Komutlar: gecmis, gecmis temizle, q / çıkış", style="dim")
        return Panel(Align.center(metin), box=ROUNDED, border_style="magenta", padding=(1, 2))

    def kısayol_paneli(self) -> Panel:
        tablo = Table(show_header=False, box=None, padding=(0, 1))
        tablo.add_column("Tuş", style="bold yellow", width=22)
        tablo.add_column("Açıklama", style="white")
        satırlar = [
            ("(12 + 8) * 3", "Çarpan/parantezli işlem"),
            ("2 ** 10", "Üs alma"),
            ("sqrt(16) / kök(25)", "Karekök"),
            ("yüzde(50) / 50%", "Yüzde hesaplama"),
            ("ans + 5", "Son sonucu kullan"),
            ("pi * 2", "Sabitler: pi, π, e"),
            ("gecmis", "İşlem geçmişini göster"),
            ("gecmis temizle", "Geçmişi sil"),
            ("q / çıkış", "Çıkış yap"),
        ]
        for tuş, açıklama in satırlar:
            tablo.add_row(tuş, açıklama)
        return Panel(tablo, title="Kısayollar", border_style="green", box=ROUNDED)

    def geçmiş_tablosu(self) -> Panel:
        tablo = Table(box=ROUNDED, border_style="blue", title="İşlem Geçmişi")
        tablo.add_column("#", style="bold cyan", width=4)
        tablo.add_column("İfade", style="white")
        tablo.add_column("Sonuç", style="bold green", justify="right")
        if not self.geçmiş:
            tablo.add_row("-", "Henüz işlem yok.", "-")
        else:
            for i, (ifade, sonuç) in enumerate(self.geçmiş, 1):
                tablo.add_row(str(i), ifade, sonuç)
        return Panel(tablo, border_style="blue")

    def çalıştır(self) -> None:
        self.console.clear()
        self.console.print(self.başlık_paneli())
        self.console.print()
        self.console.print(self.kısayol_paneli())
        self.console.print()
        self.console.print(self.geçmiş_tablosu())

        while True:
            try:
                girdi = Prompt.ask("\n[bold magenta]>[/bold magenta] ").strip()
            except (EOFError, KeyboardInterrupt):
                self.console.print("\n[bold red]Çıkılıyor...[/bold red]")
                break

            if not girdi:
                continue

            komut = girdi.lower()

            if komut in {"q", "çıkış", "cikis"}:
                self.console.print("[bold green]Hesap makinesi kapatıldı.[/bold green]")
                break

            if komut in {"gecmis", "geçmiş"}:
                self.console.clear()
                self.console.print(self.başlık_paneli())
                self.console.print()
                self.console.print(self.kısayol_paneli())
                self.console.print()
                self.console.print(self.geçmiş_tablosu())
                continue

            if komut in {"gecmis temizle", "geçmiş temizle", "gecmis sil", "geçmiş sil"}:
                self.geçmiş.clear()
                self.console.print("[bold yellow]Geçmiş temizlendi.[/bold yellow]")
                self.console.clear()
                self.console.print(self.başlık_paneli())
                self.console.print()
                self.console.print(self.kısayol_paneli())
                self.console.print()
                self.console.print(self.geçmiş_tablosu())
                continue

            try:
                sonuç = değerlendir(girdi, self.değişkenler)
                self.değişkenler["ans"] = sonuç
                sonuç_metni = _format_sonuç(sonuç)
                self.geçmiş.append((girdi, sonuç_metni))
                self.console.print(f"[bold green]Sonuç:[/bold green] {sonuç_metni}")
            except ZeroDivisionError:
                self.console.print("[bold red]Hata:[/bold red] Sıfıra bölme yapılamaz.")
            except ValueError as err:
                self.console.print(f"[bold red]Hata:[/bold red] {err}")
            except Exception as err:  # noqa: BLE001
                self.console.print(f"[bold red]Hata:[/bold red] {err}")


def main() -> None:
    app = HesapMakinesiApp()
    app.çalıştır()


if __name__ == "__main__":
    main()
