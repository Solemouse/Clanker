<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>Clanker — Text RPG (README)</title>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <style>
    body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial; background:#0b1220; color:#e8f0ff; padding:30px; }
    pre { background:#071223; padding:14px; border-radius:8px; overflow:auto; }
    .panel { max-width:900px; margin:auto; background:linear-gradient(180deg,#071426,#051423); padding:22px; border-radius:12px; box-shadow:0 10px 30px rgba(0,0,0,0.6); }
    h1 { color:#8ee0ff; }
    a.button { display:inline-block; padding:10px 14px; background:#186a8b; color:white; border-radius:8px; text-decoration:none; margin-top:8px;}
    ul { margin-left:18px; }
    code { background:#012; padding:2px 6px; border-radius:4px; }
  </style>
</head>
<body>
  <div class="panel">
    <h1>Clanker — Text RPG</h1>
    <p>A compact terminal-based RPG implementing character creation, a multi-stage world, turn-based combat, an inventory system, branching choices, and multiple endings.</p>

    <h2>Files</h2>
    <ul>
      <li><code>text_rpg.py</code> — The game. Save and run with <code>python text_rpg.py</code>.</li>
      <li><code>README.html</code> — This file.</li>
    </ul>

    <h2>Requirements</h2>
    <ul>
      <li>No external dependencies — runs with standard Python 3.x.</li>
      <li>Designed for terminal/console play (Windows cmd/PowerShell, macOS Terminal, Linux shells).</li>
    </ul>

    <h2>How to run</h2>
    <pre>python text_rpg.py</pre>

    <h2>Controls & Input</h2>
    <ul>
      <li>All choices are entered by number (or the first letter of the option).</li>
      <li>During combat you may choose: Attack, Defend, Use Magic, Use Item, or Flee.</li>
      <li>Inventory supports using and dropping items. In combat you can use consumables directly.</li>
    </ul>

    <h2>Features</h2>
    <ul>
      <li>Character creation: three classes (Warrior, Rogue, Mage) with distinct stats.</li>
      <li>Three main areas: <em>Haunted Forest</em>, <em>Enchanted Castle</em>, <em>Bandit's Lair</em>.</li>
      <li>Turn-based combat with dice-roll mechanics and randomness.</li>
      <li>Inventory & items (consumables, weapons, quest items).</li>
      <li>Branching choices tracked across the story (e.g., befriend or fight the dragon).</li>
      <li>At least three distinct endings (Good, Neutral, Bad) depending on choices & performance.</li>
      <li>Graceful error handling for invalid inputs and edge cases.</li>
    </ul>

    <h2>Extending the game</h2>
    <p>The code is commented and organized for easy extension. Typical improvements:</p>
    <ul>
      <li>Add more enemies, items, and status effects (poison, stun).</li>
      <li>Implement save/load to persist player progress.</li>
      <li>Move to a graphical version using <code>pygame</code> (visuals & sound).</li>
    </ul>

    <h2>Notes</h2>
    <p>If you want, I can now:</p>
    <ul>
      <li>Polish the text-RPG (more content / more endings).</li>
      <li>Convert this to a Pygame graphical version (as you requested earlier).</li>
      <li>Add save/load and keyboard name input improvements.</li>
    </ul>

    <p><a class="button" href="#" onclick="alert('Save the files and run with python text_rpg.py')">Quick tip: Run the game</a></p>
  </div>
</body>
</html>

