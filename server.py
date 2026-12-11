#!/usr/bin/env python3
"""
MCP Server: skill-sensitivity (Sensitivitas & Routing Intent Skill Hermes)
Author: Bagas Cihuy & Hermes Agent
Integration: configurable skill_sensitivity_engine module (see README.md)
"""

import sys
import os
from pathlib import Path

# Impor fungsi engine
sys.path.insert(0, os.environ.get("SKILL_SENSITIVITY_ENGINE_DIR", str(Path(__file__).resolve().parent)))
import skill_sensitivity_engine as engine

_required = ("SENSITIVITY_TIERS", "route_skills", "get_sensitivity_stats")
_missing = [name for name in _required if not hasattr(engine, name)]
if _missing:
    raise RuntimeError("Incompatible engine; missing exports: " + ", ".join(_missing))

from mcp.server.mcpserver import MCPServer

server = MCPServer("skill-sensitivity")

@server.tool()
def evaluate_skill_sensitivity(command: str, tier: str = "balanced", custom_threshold: float = None, limit: int = 5) -> str:
    """
    Evaluasi tingkat sensitivitas perintah terhadap skill Hermes yang dikonfigurasi.
    Gunakan untuk menentukan skill apa yang paling relevan untuk dimuat dengan skill_view(name).
    
    Argumen:
    - command: Teks perintah, permintaan pengguna, atau deskripsi pekerjaan.
    - tier: 'strict' (0.65 - presisi tinggi), 'balanced' (0.40 - seimbang), atau 'sensitive' (0.25 - recall tinggi).
    - custom_threshold: Nilai ambang batas desimal 0.0 - 1.0 (opsional).
    - limit: Jumlah rekomendasi skill teratas (default 5).
    """
    threshold = custom_threshold if custom_threshold is not None else engine.SENSITIVITY_TIERS.get(tier, 0.40)
    matches = engine.route_skills(command, threshold=threshold, max_results=limit)
    
    if not matches:
        return f"Hasil Sensitivitas: Tidak ada skill yang melampaui ambang batas {threshold} (Tier: {tier.upper()})."
        
    lines = [
        f"HASIL EVALUASI SENSITIVITAS SKILL (Ambang: {threshold} | Tier: {tier.upper()})",
        f"Perintah: \"{command}\"",
        f"Ditemukan {len(matches)} skill yang cocok:\n"
    ]
    
    for i, m in enumerate(matches, 1):
        lines.append(f"{i}. [{m['confidence']}] {m['name']} ({m['category']})")
        lines.append(f"   Perintah Muat : {m['view_command']}")
        lines.append(f"   Fungsi        : {m['description']}")
        if m.get("reasons"):
            lines.append(f"   Alasan Pemicu : {m['reasons'][0]}")
        lines.append("")
        
    return "\n".join(lines)

@server.tool()
def get_fleet_sensitivity_overview() -> str:
    """
    Melihat ikhtisar armada skill, kategori, dan konfigurasi ambang batas sensitivitas saat ini.
    """
    stats = engine.get_sensitivity_stats()
    lines = [
        "IKHTISAR ARMADA SKILL & AMBANG SENSITIVITAS:",
        f"Total Skill Terpasang : {stats['total_skills']} skill",
        f"Total Kategori        : {stats['total_categories']}",
        "\nAmbang Batas (Sensitivity Dial):",
        f"- STRICT    : {stats['tiers']['strict']} (Hanya trigger nama/perintah eksplisit)",
        f"- BALANCED  : {stats['tiers']['balanced']} (Standar operasional harian)",
        f"- SENSITIVE : {stats['tiers']['sensitive']} (Recall tinggi untuk intent implisit)",
        "\nDistribusi Kategori Terbanyak:"
    ]
    
    sorted_cats = sorted(stats["categories"].items(), key=lambda x: x[1], reverse=True)
    for cat, count in sorted_cats[:8]:
        lines.append(f"- {cat}: {count} skill")
        
    return "\n".join(lines)

if __name__ == "__main__":
    import asyncio
    asyncio.run(server.run_stdio_async())
