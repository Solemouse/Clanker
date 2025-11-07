<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Copy Clanker README</title>
<style>
  body {
    font-family: Arial, sans-serif;
    background: #0b1220;
    color: #e8f0ff;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 40px;
  }
  button {
    padding: 12px 24px;
    font-size: 16px;
    background: #186a8b;
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
  }
  button:hover {
    background: #1491b1;
  }
  textarea {
    display: none;
  }
</style>
</head>
<body>

<h1>Clanker README Copy</h1>
<p>Click the button below to copy the full README.md content:</p>
<button onclick="copyReadme()">Copy README</button>

<textarea id="readme">
# Clanker — Text RPG

A compact terminal-based RPG implementing character creation, a multi-stage world, turn-based combat, an inventory system, branching choices, and multiple endings.

---

## Files

- `text_rpg.py` — The game. Save and run with:

```bash
python text_rpg.py
