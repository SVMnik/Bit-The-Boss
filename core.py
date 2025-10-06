from abc import ABC, abstractmethod
import random

class BoundedStat:
    """Дескриптор для ограничения характеристик"""
    def __init__(self, min_val=0, max_val=100):
        self.min_val = min_val
        self.max_val = max_val
    
    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, instance, owner):
        return instance.__dict__.get(self.name, 0)
    
    def __set__(self, instance, value):
        instance.__dict__[self.name] = max(self.min_val, min(self.max_val, value))

class Human:
    """Базовый класс для всех персонажей"""
    def __init__(self, name, level=1):
        self.name = name # публичное
        self.level = level # публичное
        self._hp = 100 # защищенное
        self._mp = 50 # защищенное
        self._strength = 10
        self._agility = 10
        self._intelligence = 10
        self._max_hp = 100
        self._max_mp = 50
    
    # Дескрипторы для характеристик
    hp = BoundedStat(0, 200)
    mp = BoundedStat(0, 150)
    strength = BoundedStat(1, 50)
    agility = BoundedStat(1, 50)
    intelligence = BoundedStat(1, 50)
    
    @property
    def max_hp(self):
        return self._max_hp
    
    @property
    def max_mp(self):
        return self._max_mp
    
    @property
    def is_alive(self):
        return self.hp > 0
    
    @property
    def attack_power(self):
        return self.strength * 0.5 + self.agility * 0.3
    
    def get_hp_display(self):
        """Возвращает строку с отображением HP"""
        return f"{int(self.hp)}/{int(self.max_hp)}"
    
    def get_mp_display(self):
        """Возвращает строку с отображением MP"""
        return f"{int(self.mp)}/{int(self.max_mp)}"
    
    def __str__(self):
        return f"{self.name} (HP: {self.get_hp_display()}, MP: {self.get_mp_display()})"
    
    def __repr__(self):
        return f"{self.__class__.__name__}('{self.name}')"

class Character(Human, ABC):
    """Абстрактный класс персонажа"""
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self.skills = []
        self.effects = []
        self._cooldowns = {}
        # Инициализируем инвентарь позже, чтобы избежать циклического импорта
        self.inventory = None
    
    def init_inventory(self):
        """Инициализация инвентаря (вызывается после импорта items)"""
        from items import Inventory
        self.inventory = Inventory()
    
    @abstractmethod
    def basic_attack(self, target):
        pass
    
    @abstractmethod
    def use_skill(self, skill_index, target):
        pass
    
    def add_effect(self, effect):
        self.effects.append(effect)
        effect.on_apply(self)
    
    def remove_effect(self, effect):
        if effect in self.effects:
            self.effects.remove(effect)
            effect.on_remove(self)
    
    def update_effects(self):
        for effect in self.effects[:]:
            effect.duration -= 1
            effect.on_turn(self)
            if effect.duration <= 0:
                self.remove_effect(effect)