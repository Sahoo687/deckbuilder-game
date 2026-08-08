It is written in Python and runs right in your command-line interface, using standard text inputs (input()) and printing updated game states to the screen.
🎮 How the Game Works
The core gameplay loop revolves around resource management, tactical decisions, and deck synergy:
•	Turn-Based Combat: Each turn, you draw a hand of cards from your deck and receive a set amount of Energy (e.g., 3/3).
•	Energy Cost: Playing a card consumes Energy. Once you run out of Energy (or choose not to play more), you enter 0 to end your turn.
•	Block System: Block absorbs incoming attack damage for one turn. Unused block expires at the start of your next turn.
•	Enemy Intent: Above the hand, the game tells you what the enemy plans to do on their turn (Intent: DEFEND, ATTACK, etc.), allowing you to decide whether to attack heavily or bolster your defenses.
•	Status Effects: Effects like Vulnerable cause the target to take 50% extra damage from attacks, opening up tactical combos.
⚔️ Analyzing Your Current Turn 1
The Goblin Scout is using DEFEND (it won't attack you this turn), meaning you don't need to spend energy on Defend. You have 3 Energy available to maximize damage.
Optimal Play Sequence:
1.	Play #3 (Bash) — Costs 2 Energy.
o	Deals 8 damage to Goblin Scout (HP: 24 $\rightarrow$ 16).
o	Applies Vulnerable (+50% damage) for 2 turns.
2.	Play #1, #2, or #4 (Strike) — Costs 1 Energy.
o	Base damage is 6, but with Vulnerable, it deals 9 damage ($6 \times 1.5$).
o	Reduces Goblin Scout HP from 16 $\rightarrow$ 7.
3.	Play #0 (End Turn) — Hand discarded, turn ends.
💻 How a Game Like This is Built in Python
If you're curious about the code under the hood, games like this usually rely on fundamental Python object-oriented programming (OOP):
•	Card classes with attributes like name, energy_cost, and an effect() function.
•	Player and Enemy classes to track hp, max_hp, block, and status effects.
•	A main Game Loop (while hero.hp > 0 and enemy.hp > 0:) that controls drawing cards, prompting input, processing action effects, and evaluating win/loss conditions.
Here is how Turn 1 plays out based on your choices, followed by the start of Turn 2:
💥 Resolving Turn 1
1.	You play 3. Bash (Energy: 3/3 $\rightarrow$ 1/3)
o	Deals 8 damage to Goblin Scout (HP: 24 $\rightarrow$ 16).
o	Applies Vulnerable (2 turns).
2.	You play 1. Strike (Energy: 1/3 $\rightarrow$ 0/3)
o	Base damage (6) + 50% Vulnerable bonus = 9 damage to Goblin Scout (HP: 16 $\rightarrow$ 7).
3.	You choose 0. End Turn
o	Unused cards are discarded.
o	Goblin Scout Turn: It used DEFEND to gain 5 Block, then reduced its Vulnerable status to 1 turn remaining.
================================================== ⚔️ COMBAT: Hero vs Goblin Scout
--- TURN 2 ---
[ Hero | HP: 45/45 | Block: 0 | Energy: 3/3 ] [ Goblin Scout | HP: 7/24 | Block: 5 | Intent: ATTACK (7 dmg) | Status: Vulnerable (1 turn left) ]
Your Hand:
1.	[Strike | Energy: 1] -> Deal 6 damage
2.	[Defend | Energy: 1] -> Gain 5 block
3.	[Defend | Energy: 1] -> Gain 5 block
4.	[Strike | Energy: 1] -> Deal 6 damage
5.	[Defend | Energy: 1] -> Gain 5 block
6.	End Turn
Play a card (#) or End Turn (0):
