from abc import ABC, abstractmethod
import random

class CritMixin:
    def calculate_crit(self, user, base_damage):
        crit_chance = user.agility * 0.001
        if random.random() < crit_chance:
            crit_multiplier = 1.5 + user.intelligence * 0.01
            crit_damage = base_damage * crit_multiplier
            return crit_damage, True
        return base_damage, False

class Skill(ABC):
    def __init__(self, name, mp_cost, cooldown=0):
        self.name = name
        self.mp_cost = mp_cost
        self.cooldown = cooldown
    
    @abstractmethod
    def use(self, user, target):
        pass

class Fireball(Skill, CritMixin):
    def __init__(self):
        super().__init__("Огненный шар", 15, 2)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        base_damage = user.intelligence * 1.2 + random.randint(10, 20)
        damage, is_crit = self.calculate_crit(user, base_damage)
        
        target.hp -= damage
        
        if is_crit:
            return f"{user.name} использует {self.name} на {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            return f"{user.name} использует {self.name} на {target.name} и наносит {int(damage)} урона!"

class Heal(Skill):
    def __init__(self):
        super().__init__("Лечение", 20, 3)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        heal_amount = user.intelligence * 0.6 + random.randint(10, 20)
        target.hp = min(target.hp + heal_amount, target._max_hp if hasattr(target, '_max_hp') else 200)
        return f"{user.name} использует {self.name} на {target.name} и восстанавливает {int(heal_amount)} HP!"

class PowerStrike(Skill, CritMixin):
    def __init__(self):
        super().__init__("Мощный удар", 10, 2)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        base_damage = user.strength * 1.0 + random.randint(12, 18)
        damage, is_crit = self.calculate_crit(user, base_damage)
        
        target.hp -= damage
        
        if is_crit:
            return f"{user.name} использует {self.name} на {target.name} и наносит КРИТИЧЕСКИЙ {int(damage)} урона!"
        else:
            return f"{user.name} использует {self.name} на {target.name} и наносит {int(damage)} урона!"

class Shield(Skill):
    def __init__(self):
        super().__init__("Щит", 15, 4)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        from effects import ShieldEffect
        effect = ShieldEffect(3)
        target.add_effect(effect)
        return f"{user.name} использует {self.name} на {target.name}!"

class PoisonSkill(Skill):
    def __init__(self):
        super().__init__("Отравление", 10, 3)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        from effects import Poison
        effect = Poison(3)
        target.add_effect(effect)
        return f"{user.name} использует {self.name} на {target.name}!"

class RegenerationSkill(Skill):
    def __init__(self):
        super().__init__("Регенерация", 15, 4)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        from effects import Regeneration
        effect = Regeneration(3)
        target.add_effect(effect)
        return f"{user.name} использует {self.name} на {target.name}!"

class Mimic(Skill):
    """Навык копирования - позволяет скопировать последний использованный навык противника"""
    def __init__(self):
        super().__init__("Копирование", 20, 3)
        self.copied_skill = None
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        # Ищем последний использованный навык цели
        if hasattr(target, 'last_used_skill') and target.last_used_skill:
            self.copied_skill = target.last_used_skill
            user.mp -= self.mp_cost
            return f"{user.name} копирует навык {self.copied_skill.name} у {target.name}!"
        else:
            return f"{target.name} не использовал навыки для копирования!"

class Transform(Skill):
    """Навык трансформации - временно усиливает характеристики"""
    def __init__(self):
        super().__init__("Трансформация", 25, 4)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"Недостаточно маны для {self.name}!"
        
        user.mp -= self.mp_cost
        
        # Проверяем, что цель может трансформироваться (только Shapeshifter)
        if not hasattr(target, 'transformed'):
            return f"{target.name} не может быть трансформирован!"
        
        # Сохраняем оригинальные характеристики
        if not target.transformed:
            target.original_stats = {
                'strength': target.strength,
                'agility': target.agility,
                'intelligence': target.intelligence
            }
        
        # Усиливаем характеристики
        target.strength += 8
        target.agility += 6
        target.intelligence += 4
        target.transformed = True
        
        from effects import TransformEffect
        effect = TransformEffect(3, target.original_stats)
        target.add_effect(effect)
        
        return f"{user.name} трансформирует {target.name}! Сила +8, Ловкость +6, Интеллект +4!"

class BossAttack(Skill):
    def __init__(self):
        super().__init__("Удар хвостом", 0, 1)
    
    def use(self, user, target):
        damage = user.strength * 0.8 + random.randint(8, 15)
        target.hp -= damage
        return f"{user.name} использует {self.name} на {target.name} и наносит {int(damage)} урона!"

class BossHeal(Skill):
    def __init__(self):
        super().__init__("Регенерация", 30, 4)
    
    def use(self, user, target):
        if user.mp < self.mp_cost:
            return f"{user.name} пытается использовать {self.name}, но не хватает маны!"
        
        user.mp -= self.mp_cost
        heal_amount = user.max_hp * 0.1
        user.hp = min(user.max_hp, user.hp + heal_amount)
        return f"{user.name} использует {self.name} и восстанавливает {int(heal_amount)} HP!"