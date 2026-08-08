import random
import time
from typing import List, Dict, Optional

# ============================================================================
# 1. STATUS EFFECTS & DOMAIN MODELS
# ============================================================================

class StatusEffect:
    """Represents temporary conditions on entities like Poison or Vulnerable."""
    def __init__(self, name: str, duration: int):
        self.name = name
        self.duration = duration

    def apply_turn_start(self, entity: 'Entity') -> None:
        pass

    def apply_turn_end(self, entity: 'Entity') -> None:
        pass


class PoisonStatus(StatusEffect):
    def __init__(self, stacks: int):
        super().__init__("Poison", stacks)

    def apply_turn_start(self, entity: 'Entity') -> None:
        if self.duration > 0:
            damage = self.duration
            entity.hp = max(0, entity.hp - damage)
            print(f"  🧪 {entity.name} took {damage} damage from Poison! ({entity.hp}/{entity.max_hp} HP)")
            self.duration -= 1


class VulnerableStatus(StatusEffect):
    def __init__(self, turns: int):
        super().__init__("Vulnerable", turns)

    def apply_turn_end(self, entity: 'Entity') -> None:
        if self.duration > 0:
            self.duration -= 1


class Entity:
    """Base class for all combatants (Player and Enemies)."""
    
    def __init__(self, name: str, max_hp: int):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.block = 0
        self.statuses: Dict[str, StatusEffect] = {}

    def take_damage(self, amount: int) -> int:
        if amount <= 0:
            return 0

        # Apply Vulnerable modifier (+50% incoming damage)
        if "Vulnerable" in self.statuses and self.statuses["Vulnerable"].duration > 0:
            amount = int(amount * 1.5)

        unblocked_damage = max(0, amount - self.block)
        self.block = max(0, self.block - amount)
        self.hp = max(0, self.hp - unblocked_damage)
        return unblocked_damage

    def add_block(self, amount: int) -> None:
        self.block += amount

    def reset_block(self) -> None:
        self.block = 0

    def apply_status(self, status: StatusEffect) -> None:
        if status.name in self.statuses:
            self.statuses[status.name].duration += status.duration
        else:
            self.statuses[status.name] = status

    def process_turn_start_statuses(self) -> None:
        for status in list(self.statuses.values()):
            status.apply_turn_start(self)

    def process_turn_end_statuses(self) -> None:
        for status in list(self.statuses.values()):
            status.apply_turn_end(self)

    def is_alive(self) -> bool:
        return self.hp > 0


# ============================================================================
# 2. CARDS & COMMAND PATTERN
# ============================================================================

class Card:
    """Command Pattern base class for playable cards."""
    
    def __init__(self, name: str, cost: int, description: str, price: int = 50):
        self.name = name
        self.cost = cost
        self.description = description
        self.price = price

    def execute(self, caster: Entity, target: Entity) -> None:
        raise NotImplementedError("Subclasses must implement execute().")

    def __repr__(self) -> str:
        return f"[{self.name} | Energy: {self.cost}] -> {self.description}"


class AttackCard(Card):
    def __init__(self, name: str, cost: int, damage: int, price: int = 40):
        super().__init__(name, cost, f"Deal {damage} damage", price)
        self.damage = damage

    def execute(self, caster: Entity, target: Entity) -> None:
        dealt = target.take_damage(self.damage)
        print(f"  ⚔️  {caster.name} played {self.name}! Dealt {dealt} damage to {target.name}.")


class ShieldCard(Card):
    def __init__(self, name: str, cost: int, block: int, price: int = 40):
        super().__init__(name, cost, f"Gain {block} block", price)
        self.block = block

    def execute(self, caster: Entity, target: Entity) -> None:
        caster.add_block(self.block)
        print(f"  🛡️  {caster.name} played {self.name}! Gained {self.block} block.")


class PoisonCard(Card):
    def __init__(self, name: str = "Poison Dart", cost: int = 1, poison_stacks: int = 4):
        super().__init__(name, cost, f"Apply {poison_stacks} Poison to target", price=60)
        self.poison_stacks = poison_stacks

    def execute(self, caster: Entity, target: Entity) -> None:
        target.apply_status(PoisonStatus(self.poison_stacks))
        print(f"  🧪 {caster.name} played {self.name}! Applied {self.poison_stacks} Poison to {target.name}.")


class BashCard(Card):
    def __init__(self, name: str = "Bash", cost: int = 2, damage: int = 8, vuln_turns: int = 2):
        super().__init__(name, cost, f"Deal {damage} dmg & apply {vuln_turns} turns Vulnerable (+50% dmg)", price=65)
        self.damage = damage
        self.vuln_turns = vuln_turns

    def execute(self, caster: Entity, target: Entity) -> None:
        dealt = target.take_damage(self.damage)
        target.apply_status(VulnerableStatus(self.vuln_turns))
        print(f"  💥 {caster.name} played {self.name}! Dealt {dealt} damage and applied Vulnerable.")


class HealCard(Card):
    def __init__(self, name: str = "First Aid", cost: int = 1, heal: int = 6):
        super().__init__(name, cost, f"Restore {heal} HP", price=75)
        self.heal = heal

    def execute(self, caster: Entity, target: Entity) -> None:
        caster.hp = min(caster.max_hp, caster.hp + self.heal)
        print(f"  💖 {caster.name} played {self.name}! Restored {self.heal} HP.")


# ============================================================================
# 3. DECK & FACTORY
# ============================================================================

class Deck:
    def __init__(self, starter_cards: List[Card]):
        self.draw_pile: List[Card] = starter_cards.copy()
        self.hand: List[Card] = []
        self.discard_pile: List[Card] = []
        random.shuffle(self.draw_pile)

    def draw(self, count: int = 5) -> None:
        for _ in range(count):
            if not self.draw_pile:
                if not self.discard_pile:
                    break
                self.draw_pile = self.discard_pile.copy()
                self.discard_pile.clear()
                random.shuffle(self.draw_pile)
                print("  🔄 Draw pile empty! Shuffling discard pile back into draw pile.")

            card = self.draw_pile.pop()
            self.hand.append(card)

    def discard_hand(self) -> None:
        self.discard_pile.extend(self.hand)
        self.hand.clear()

    def add_card(self, card: Card) -> None:
        self.discard_pile.append(card)


class CardFactory:
    @staticmethod
    def get_starter_deck() -> List[Card]:
        return [
            AttackCard("Strike", 1, 6),
            AttackCard("Strike", 1, 6),
            AttackCard("Strike", 1, 6),
            ShieldCard("Defend", 1, 5),
            ShieldCard("Defend", 1, 5),
            BashCard("Bash", 2, 8, 2)
        ]

    @staticmethod
    def get_reward_pool() -> List[Card]:
        return [
            AttackCard("Twin Strike", 1, 9),
            ShieldCard("Iron Wall", 2, 14),
            PoisonCard("Poison Dart", 1, 5),
            HealCard("First Aid", 1, 7),
            AttackCard("Heavy Blow", 2, 18)
        ]


# ============================================================================
# 4. PLAYER, ENEMY, AND SHOP
# ============================================================================

class Player(Entity):
    def __init__(self, name: str, max_hp: int = 40, max_energy: int = 3):
        super().__init__(name, max_hp)
        self.max_energy = max_energy
        self.energy = max_energy
        self.gold = 50
        self.deck = Deck(CardFactory.get_starter_deck())

    def reset_energy(self) -> None:
        self.energy = self.max_energy


class Enemy(Entity):
    def __init__(self, name: str, max_hp: int, base_damage: int, is_boss: bool = False):
        super().__init__(name, max_hp)
        self.base_damage = base_damage
        self.is_boss = is_boss
        self.next_intent = "ATTACK"

    def choose_intent(self) -> None:
        if self.is_boss and self.hp < (self.max_hp * 0.4):
            self.next_intent = random.choice(["HEAVY_ATTACK", "DEFEND"])
        else:
            self.next_intent = random.choice(["ATTACK", "ATTACK", "DEFEND", "DEBUFF"])

    def execute_turn(self, player: Player) -> None:
        if self.next_intent == "ATTACK":
            dealt = player.take_damage(self.base_damage)
            print(f"  👹 {self.name} attacked for {self.base_damage}! ({dealt} damage taken)")
        elif self.next_intent == "HEAVY_ATTACK":
            dmg = int(self.base_damage * 1.6)
            dealt = player.take_damage(dmg)
            print(f"  💥 {self.name} unleashed a ENRAGED strike for {dmg}! ({dealt} damage taken)")
        elif self.next_intent == "DEBUFF":
            player.apply_status(VulnerableStatus(2))
            print(f"  👁️  {self.name} cast a curse! {player.name} is now Vulnerable for 2 turns.")
        else:
            block_gain = 8 if self.is_boss else 5
            self.add_block(block_gain)
            print(f"  🛡️  {self.name} hunkered down and gained {block_gain} block.")


class MerchantShop:
    """Inter-floor shop system to purchase cards or remove unneeded strikes."""
    
    @staticmethod
    def visit(player: Player) -> None:
        inventory = random.sample(CardFactory.get_reward_pool(), 3)
        print("\n" + "=" * 50)
        print(f" 🛍️  MERCHANT'S SHOP | Your Gold: 💰 {player.gold}")
        print("=" * 50)

        while True:
            print("\nAvailable Items:")
            for idx, card in enumerate(inventory, 1):
                print(f"  {idx}. Buy {card.name} ({card.description}) - 💰 {card.price} Gold")
            print(f"  4. Remove a card from deck - 💰 40 Gold")
            print("  0. Leave Shop")

            choice = input("\nSelect an option: ").strip()
            if choice == "0":
                break
            elif choice in ["1", "2", "3"]:
                idx = int(choice) - 1
                card = inventory[idx]
                if player.gold >= card.price:
                    player.gold -= card.price
                    player.deck.add_card(card)
                    print(f"  ✅ Purchased {card.name}!")
                    inventory.pop(idx)
                else:
                    print("  ❌ Not enough gold!")
            elif choice == "4":
                if player.gold >= 40:
                    all_cards = player.deck.draw_pile + player.deck.discard_pile
                    if not all_cards:
                        print("  ❌ No cards available to remove!")
                        continue
                    print("\nChoose a card to permanently remove:")
                    for i, c in enumerate(all_cards, 1):
                        print(f"  {i}. {c.name}")
                    rem_choice = input("Card number: ").strip()
                    if rem_choice.isdigit() and 1 <= int(rem_choice) <= len(all_cards):
                        rem_card = all_cards[int(rem_choice) - 1]
                        if rem_card in player.deck.draw_pile:
                            player.deck.draw_pile.remove(rem_card)
                        elif rem_card in player.deck.discard_pile:
                            player.deck.discard_pile.remove(rem_card)
                        player.gold -= 40
                        print(f"  🔥 Removed {rem_card.name} from your deck!")
                else:
                    print("  ❌ Not enough gold to remove a card!")


# ============================================================================
# 5. COMBAT ENGINE & MAIN ROUTINE
# ============================================================================

class CombatEngine:
    def __init__(self, player: Player, enemy: Enemy):
        self.player = player
        self.enemy = enemy

    def start_combat(self) -> bool:
        print("\n" + "=" * 50)
        print(f" ⚔️  COMBAT: {self.player.name} vs {self.enemy.name}")
        print("=" * 50)

        turn = 1
        while self.player.is_alive() and self.enemy.is_alive():
            print(f"\n--- TURN {turn} ---")
            self._player_turn()
            if not self.enemy.is_alive():
                gold_earned = random.randint(25, 40)
                if self.enemy.is_boss:
                    gold_earned += 50
                self.player.gold += gold_earned
                print(f"\n🎉 Victory! You defeated {self.enemy.name} and earned 💰 {gold_earned} Gold!")
                return True

            self._enemy_turn()
            if not self.player.is_alive():
                print(f"\n💀 Game Over! You were defeated by {self.enemy.name}.")
                return False

            turn += 1

        return self.player.is_alive()

    def _player_turn(self) -> None:
        self.player.reset_block()
        self.player.reset_energy()
        self.player.process_turn_start_statuses()
        self.player.deck.draw(5)
        self.enemy.choose_intent()

        while self.enemy.is_alive():
            # Render HUD
            vuln_str = " (Vulnerable!)" if "Vulnerable" in self.player.statuses and self.player.statuses["Vulnerable"].duration > 0 else ""
            print(f"\n[ {self.player.name}{vuln_str} | HP: {self.player.hp}/{self.player.max_hp} | Block: {self.player.block} | Energy: {self.player.energy}/{self.player.max_energy} ]")
            print(f"[ {self.enemy.name} | HP: {self.enemy.hp}/{self.enemy.max_hp} | Block: {self.enemy.block} | Intent: {self.enemy.next_intent} ]")
            print("-" * 50)
            print("Your Hand:")
            for idx, card in enumerate(self.player.deck.hand, 1):
                print(f"  {idx}. {card}")

            print("  0. End Turn")
            
            choice = input("\nPlay a card (#) or End Turn (0): ").strip()
            
            if choice == "0":
                break
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(self.player.deck.hand):
                    card = self.player.deck.hand[idx]
                    if self.player.energy >= card.cost:
                        self.player.energy -= card.cost
                        played_card = self.player.deck.hand.pop(idx)
                        played_card.execute(self.player, self.enemy)
                        self.player.deck.discard_pile.append(played_card)
                    else:
                        print("\n❌ Not enough energy!")
                else:
                    print("\n❌ Invalid card choice.")

        self.player.deck.discard_hand()
        self.player.process_turn_end_statuses()

    def _enemy_turn(self) -> None:
        print(f"\n--- {self.enemy.name}'s Turn ---")
        time.sleep(1)
        self.enemy.reset_block()
        self.enemy.process_turn_start_statuses()
        if self.enemy.is_alive():
            self.enemy.execute_turn(self.player)
            self.enemy.process_turn_end_statuses()


class GameRunner:
    def __init__(self):
        self.player = Player("Hero", max_hp=45, max_energy=3)
        self.dungeon = [
            Enemy("Goblin Scout", max_hp=24, base_damage=6),
            Enemy("Orc Warrior", max_hp=38, base_damage=9),
            Enemy("Shadow Drake (BOSS)", max_hp=65, base_damage=12, is_boss=True)
        ]

    def run(self) -> None:
        print("=" * 60)
        print("   🃏 WELCOME TO THE EXPANDED PYTHON DECKBUILDER DUNGEON 🃏   ")
        print("=" * 60)

        for floor, enemy in enumerate(self.dungeon, 1):
            print(f"\n📍 Entering Floor {floor}: Facing {enemy.name}!")
            engine = CombatEngine(self.player, enemy)
            won = engine.start_combat()

            if not won:
                print("\nYour run ended. Better luck next time!")
                return

            # Rest Site & Shop Mechanics between encounters
            if floor < len(self.dungeon):
                self.intermission_menu()

        print("\n🏆 VICTORY! You conquered all floors and slain the Shadow Drake!")

    def intermission_menu(self) -> None:
        while True:
            print("\n" + "=" * 40)
            print(" 🔥 CAMPFIRE INTERMISSION")
            print("=" * 40)
            print(f" Current HP: {self.player.hp}/{self.player.max_hp} | Gold: 💰 {self.player.gold}")
            print(" 1. Rest (Heal 12 HP)")
            print(" 2. Visit Merchant Shop")
            print(" 3. Add Random Combat Reward Card")
            print(" 4. Continue to Next Floor")

            choice = input("\nChoose an option (1-4): ").strip()
            if choice == "1":
                self.player.hp = min(self.player.max_hp, self.player.hp + 12)
                print(f"  ❤️ Rested by the fire. Healed to {self.player.hp}/{self.player.max_hp} HP.")
                break
            elif choice == "2":
                MerchantShop.visit(self.player)
            elif choice == "3":
                reward = random.choice(CardFactory.get_reward_pool())
                self.player.deck.add_card(reward)
                print(f"  🎁 Added {reward.name} to your deck!")
                break
            elif choice == "4":
                break


if __name__ == "__main__":
    game = GameRunner()
    game.run()