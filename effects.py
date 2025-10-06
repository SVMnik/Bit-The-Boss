class Effect:
    def __init__(self, name, duration):
        self.name = name
        self.duration = duration
    
    def on_apply(self, target):
        pass
    
    def on_remove(self, target):
        pass
    
    def on_turn(self, target):
        pass

class Poison(Effect):
    def __init__(self, duration=3):
        super().__init__("Яд", duration)
    
    def on_apply(self, target):
        print(f"{target.name} отравлен!")
    
    def on_turn(self, target):
        damage = 5
        target.hp -= damage
        print(f"{target.name} получает {damage} урона от яда")
    
    def on_remove(self, target):
        print(f"{target.name} больше не отравлен")

class Regeneration(Effect):
    def __init__(self, duration=3):
        super().__init__("Регенерация", duration)
    
    def on_apply(self, target):
        print(f"{target.name} начинает регенерировать!")
    
    def on_turn(self, target):
        heal = 8
        target.hp += heal
        print(f"{target.name} восстанавливает {heal} HP от регенерации")
    
    def on_remove(self, target):
        print(f"Регенерация {target.name} закончилась")

class ShieldEffect(Effect):
    def __init__(self, duration=2):
        super().__init__("Щит", duration)
        self.original_agility = 0
    
    def on_apply(self, target):
        self.original_agility = target.agility
        target.agility += 5
        print(f"{target.name} получает щит (+5 к ловкости)")
    
    def on_remove(self, target):
        target.agility = self.original_agility
        print(f"Щит {target.name} исчезает")

class StrengthBoost(Effect):
    """Эффект увеличения силы"""
    def __init__(self, duration=3):
        super().__init__("Усиление силы", duration)
        self.original_strength = 0
        self.boost_amount = 5
    
    def on_apply(self, target):
        self.original_strength = target.strength
        target.strength += self.boost_amount
        print(f"{target.name} получает +{self.boost_amount} к силе!")
    
    def on_remove(self, target):
        target.strength = self.original_strength
        print(f"Усиление силы {target.name} заканчивается")

class AgilityBoost(Effect):
    """Эффект увеличения ловкости"""
    def __init__(self, duration=3):
        super().__init__("Усиление ловкости", duration)
        self.original_agility = 0
        self.boost_amount = 5
    
    def on_apply(self, target):
        self.original_agility = target.agility
        target.agility += self.boost_amount
        print(f"{target.name} получает +{self.boost_amount} к ловкости!")
    
    def on_remove(self, target):
        target.agility = self.original_agility
        print(f"Усиление ловкости {target.name} заканчивается")

class TransformEffect(Effect):
    """Эффект трансформации для Перевертыша"""
    def __init__(self, duration=3, original_stats=None):
        super().__init__("Трансформация", duration)
        self.original_stats = original_stats
    
    def on_apply(self, target):
        print(f"{target.name} трансформировался!")
    
    def on_remove(self, target):
        if self.original_stats and hasattr(target, 'transform_back'):
            result = target.transform_back()
            print(result)
        print(f"Трансформация {target.name} заканчивается")