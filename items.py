from abc import ABC, abstractmethod

class Item(ABC):
    """Абстрактный класс предмета"""
    def __init__(self, name, description, value=0):
        self.name = name
        self.description = description
        self.value = value
    
    @abstractmethod
    def use(self, user, target):
        pass
    
    def __str__(self):
        return f"{self.name}: {self.description}"
    
    def __repr__(self):
        return f"{self.__class__.__name__}('{self.name}')"

class HealthPotion(Item):
    """Зелье здоровья"""
    def __init__(self):
        super().__init__("Зелье здоровья", "Восстанавливает 50 HP", 50)
    
    def use(self, user, target):
        heal_amount = 50
        max_hp = getattr(target, '_max_hp', 200)
        old_hp = target.hp
        target.hp = min(target.hp + heal_amount, max_hp)
        actual_heal = target.hp - old_hp
        return f"{user.name} использует {self.name} на {target.name} и восстанавливает {actual_heal} HP!"

class ManaPotion(Item):
    """Зелье маны"""
    def __init__(self):
        super().__init__("Зелье маны", "Восстанавливает 30 MP", 30)
    
    def use(self, user, target):
        restore_amount = 30
        old_mp = target.mp
        target.mp = min(target.mp + restore_amount, 150)
        actual_restore = target.mp - old_mp
        return f"{user.name} использует {self.name} на {target.name} и восстанавливает {actual_restore} MP!"

class StrengthElixir(Item):
    """Эликсир силы"""
    def __init__(self):
        super().__init__("Эликсир силы", "Увеличивает силу на 5 на 3 хода", 75)
    
    def use(self, user, target):
        from effects import StrengthBoost
        effect = StrengthBoost(3)
        target.add_effect(effect)
        return f"{user.name} использует {self.name} на {target.name} и увеличивает силу!"

class Bomb(Item):
    """Бомба"""
    def __init__(self):
        super().__init__("Бомба", "Наносит 25 урона всем врагам", 40)
    
    def use(self, user, targets):
        damage = 25
        results = []
        for target in targets:
            if target.is_alive:
                old_hp = target.hp
                target.hp = max(0, target.hp - damage)
                actual_damage = old_hp - target.hp
                results.append(f"{target.name} получает {actual_damage} урона от бомбы")
        
        if not results:
            return "Бомба не попала ни в кого!"
        
        return "\n".join(results)

class Inventory:
    """Класс инвентаря"""
    def __init__(self):
        self.items = []
        self.max_size = 10
    
    def add_item(self, item):
        """Добавить предмет в инвентарь"""
        if len(self.items) < self.max_size:
            self.items.append(item)
            return True
        return False
    
    def remove_item(self, item):
        """Удалить предмет из инвентаря"""
        if item in self.items:
            self.items.remove(item)
            return True
        return False
    
    def get_item(self, index):
        """Получить предмет по индексу"""
        if 0 <= index < len(self.items):
            return self.items[index]
        return None
    
    def display(self):
        """Показать содержимое инвентаря"""
        if not self.items:
            return "Инвентарь пуст"
        
        result = "Инвентарь:\n"
        for i, item in enumerate(self.items):
            result += f"{i + 1}. {item.name} - {item.description}\n"
        return result
    
    def __len__(self):
        return len(self.items)
    
    def __contains__(self, item):
        return item in self.items
    
    def __iter__(self):
        return iter(self.items)