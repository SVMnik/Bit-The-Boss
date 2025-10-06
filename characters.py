from core import Character
from skills import Fireball, Heal, PowerStrike, Shield, PoisonSkill, RegenerationSkill, Mimic, Transform
import random

# Разные реализации basic_attack

class Warrior(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self._max_hp = 120 + level * 15
        self._max_mp = 30 + level * 8
        self.hp = self._max_hp
        self.mp = self._max_mp
        self.strength = 15 + level * 3
        self.agility = 8 + level * 1.5
        self.intelligence = 5 + level
        self.skills = [PowerStrike(), Shield()]
        self.init_inventory()
    
    def basic_attack(self, target):
        base_damage = self.attack_power + random.randint(3, 8)
        crit_chance = self.agility * 0.001
        if random.random() < crit_chance:
            damage = base_damage * 1.5
            target.hp -= damage
            return f"{self.name} атакует {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            target.hp -= base_damage
            return f"{self.name} атакует {target.name} и наносит {int(base_damage)} урона!"
    
    def use_skill(self, skill_index, target):
        if 0 <= skill_index < len(self.skills):
            return self.skills[skill_index].use(self, target)
        return "Неверный навык!"

class Mage(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self._max_hp = 80 + level * 8
        self._max_mp = 80 + level * 12
        self.hp = self._max_hp
        self.mp = self._max_mp
        self.strength = 5 + level
        self.agility = 10 + level * 1.5
        self.intelligence = 15 + level * 3
        self.skills = [Fireball(), PoisonSkill()]
        self.init_inventory()
    
    def basic_attack(self, target):
        base_damage = self.intelligence * 0.5 + random.randint(2, 6)
        crit_chance = self.agility * 0.001
        if random.random() < crit_chance:
            damage = base_damage * 1.5
            target.hp -= damage
            return f"{self.name} атакует магией {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            target.hp -= base_damage
            return f"{self.name} атакует магией {target.name} и наносит {int(base_damage)} урона!"
    
    def use_skill(self, skill_index, target):
        if 0 <= skill_index < len(self.skills):
            return self.skills[skill_index].use(self, target)
        return "Неверный навык!"

class Healer(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self._max_hp = 90 + level * 10
        self._max_mp = 70 + level * 10
        self.hp = self._max_hp
        self.mp = self._max_mp
        self.strength = 6 + level
        self.agility = 9 + level * 1.5
        self.intelligence = 12 + level * 2.5
        self.skills = [Heal(), RegenerationSkill()]
        self.init_inventory()
    
    def basic_attack(self, target):
        base_damage = self.intelligence * 0.2 + random.randint(1, 3)
        crit_chance = self.agility * 0.001
        if random.random() < crit_chance:
            damage = base_damage * 1.5
            target.hp -= damage
            return f"{self.name} атакует {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            target.hp -= base_damage
            return f"{self.name} атакует {target.name} и наносит {int(base_damage)} урона!"
    
    def use_skill(self, skill_index, target):
        if 0 <= skill_index < len(self.skills):
            return self.skills[skill_index].use(self, target)
        return "Неверный навык!"

class Shapeshifter(Character):
    """Перевертыш - может менять свою форму и копировать навыки"""
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self._max_hp = 100 + level * 12
        self._max_mp = 60 + level * 10
        self.hp = self._max_hp
        self.mp = self._max_mp
        self.strength = 10 + level * 2
        self.agility = 12 + level * 2
        self.intelligence = 10 + level * 2
        self.skills = [Mimic(), Transform()]
        self.original_stats = None
        self.transformed = False
        self.init_inventory()
    
    def basic_attack(self, target):
        if self.transformed:
            # В форме используем усиленную атаку
            base_damage = (self.strength + self.agility) * 0.4 + random.randint(4, 8)
        else:
            # Обычная атака
            base_damage = self.attack_power + random.randint(3, 7)
        
        crit_chance = self.agility * 0.001
        if random.random() < crit_chance:
            damage = base_damage * 1.5
            target.hp -= damage
            return f"{self.name} атакует {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            target.hp -= base_damage
            return f"{self.name} атакует {target.name} и наносит {int(base_damage)} урона!"
    
    def use_skill(self, skill_index, target):
        if 0 <= skill_index < len(self.skills):
            return self.skills[skill_index].use(self, target)
        return "Неверный навык!"
    
    def transform_back(self):
        """Возвращение в исходную форму"""
        if self.transformed and self.original_stats:
            self.strength = self.original_stats['strength']
            self.agility = self.original_stats['agility'] 
            self.intelligence = self.original_stats['intelligence']
            self.transformed = False
            self.original_stats = None
            return f"{self.name} возвращается в свою обычную форму!"
        return ""

class BossStrategy:
    """Стратегия поведения босса"""
    def execute(self, boss, targets):
        pass

class AggressiveStrategy(BossStrategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return "Нет целей для атаки!"
        
        target = random.choice(alive_targets)
        return boss.skills[0].use(boss, target)

class DefensiveStrategy(BossStrategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return "Нет целей для атаки!"
        
        if boss.hp < boss.max_hp * 0.3 and not boss.heal_used and boss.mp >= 30:
            boss.heal_used = True
            return boss.skills[1].use(boss, boss)
        else:
            target = random.choice(alive_targets)
            return boss.skills[0].use(boss, target)

class Boss(Character):
    def __init__(self, name="Дракон", level=5):
        super().__init__(name, level)
        
        base_hp = 200 + level * 30
        base_mp = 80 + level * 15
        
        # Устанавливаем характеристики через базовый класс
        self._max_hp = base_hp
        self._max_mp = base_mp
        self._hp = base_hp
        self._mp = base_mp
        self._strength = 18 + level * 2
        self._agility = 10 + level * 1.5
        self._intelligence = 8 + level * 1.5
        
        from skills import BossAttack, BossHeal
        self.skills = [BossAttack(), BossHeal()]
        self.strategies = {
            'aggressive': AggressiveStrategy(),
            'defensive': DefensiveStrategy()
        }
        self.current_strategy = 'aggressive'
        self.heal_used = False
        # Боссу не нужен инвентарь
    
    @property
    def max_hp(self):
        return self._max_hp
    
    @property
    def max_mp(self):
        return self._max_mp
    
    @property
    def hp(self):
        return self._hp
    
    @hp.setter
    def hp(self, value):
        self._hp = max(0, min(value, self._max_hp))
    
    @property
    def mp(self):
        return self._mp
    
    @mp.setter
    def mp(self, value):
        self._mp = max(0, min(value, self._max_mp))
    
    @property
    def strength(self):
        return self._strength
    
    @strength.setter
    def strength(self, value):
        self._strength = max(1, min(value, 50))
    
    @property
    def agility(self):
        return self._agility
    
    @agility.setter
    def agility(self, value):
        self._agility = max(1, min(value, 50))
    
    @property
    def intelligence(self):
        return self._intelligence
    
    @intelligence.setter
    def intelligence(self, value):
        self._intelligence = max(1, min(value, 50))
    
    def basic_attack(self, target):
        damage = self.attack_power + random.randint(5, 10)
        target.hp -= damage
        return f"{self.name} атакует {target.name} и наносит {int(damage)} урона!"
    
    def use_skill(self, skill_index, target):
        pass
    
    def take_turn(self, targets):
        if self.hp < self.max_hp * 0.3 and self.current_strategy != 'defensive':
            self.current_strategy = 'defensive'
            self.heal_used = False
            print(f"{self.name} переходит в защитный режим!")
        
        return self.strategies[self.current_strategy].execute(self, targets)