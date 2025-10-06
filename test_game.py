# test_game.py
"""
Демонстрационная тестовая игра для автоматического тестирования
"""
import pytest
import sys
import os

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from characters import Warrior, Mage, Healer, Shapeshifter, Boss
from battle import Battle, TurnOrder  # Импортируем TurnOrder напрямую
from items import HealthPotion, ManaPotion, StrengthElixir, Bomb
from skills import Fireball, Heal, PowerStrike, Shield, PoisonSkill, RegenerationSkill, Mimic, Transform
from effects import Poison, Regeneration, ShieldEffect, StrengthBoost, TransformEffect
import random

def run_demo_game():
    """Запуск демонстрационной игры с фиксированным сценарием"""
    print("=" * 60)
    print("ДЕМО-РЕЖИМ: АВТОМАТИЧЕСКАЯ ТЕСТОВАЯ ИГРА")
    print("=" * 60)
    
    # Создаем сбалансированную группу
    party = [
        Warrior("Боромир"),
        Mage("Гэндальф"),
        Healer("Арвен"),
        Shapeshifter("Беорн")
    ]
    
    # Добавляем предметы
    for character in party:
        character.inventory.add_item(HealthPotion())
        character.inventory.add_item(ManaPotion())
    
    # Создаем босса средней сложности
    boss = Boss("Балрог", level=5)
    
    # Создаем бой с фиксированным seed для повторяемости
    battle = Battle(party, boss)
    battle.set_seed(12345)
    
    print("ГРУППА:")
    for char in party:
        print(f"  - {char.name} ({char.__class__.__name__}): HP {char.get_hp_display()}")
    
    print(f"\nБОСС: {boss.name} | Уровень: {boss.level} | HP: {boss.get_hp_display()}")
    print("\nНАЧАЛО АВТОМАТИЧЕСКОГО БОЯ...")
    
    # Автоматическая симуляция боя
    max_rounds = 20
    for round_num in range(max_rounds):
        print(f"\n{'='*30} РАУНД {round_num + 1} {'='*30}")
        
        victory = battle.execute_round()
        
        if victory == "party":
            print(f"\n🎉 ПОБЕДА! Босс повержен на раунде {round_num + 1}!")
            break
        elif victory == "boss":
            print(f"\n💀 ПОРАЖЕНИЕ! Группа уничтожена на раунде {round_num + 1}!")
            break
    else:
        print(f"\n⏰ Бой достиг максимального количества раундов ({max_rounds})!")
    
    # Статистика боя
    print("\n" + "="*50)
    print("СТАТИСТИКА БОЯ:")
    print(f"Всего раундов: {battle.round}")
    print(f"Выжившие: {[char.name for char in party if char.is_alive]}")
    print(f"Босс: {'💀 МЕРТВ' if not boss.is_alive else '❤️ ЖИВ'}")

def run_quick_test():
    """Быстрый тест всех классов"""
    print("\n" + "="*50)
    print("БЫСТРЫЙ ТЕСТ КЛАССОВ")
    print("=" * 50)
    
    test_chars = [
        Warrior("Тест-Воин"),
        Mage("Тест-Маг"), 
        Healer("Тест-Лекарь"),
        Shapeshifter("Тест-Перевертыш")
    ]
    
    dummy_target = Warrior("Манекен")
    
    for char in test_chars:
        print(f"\nТестируем {char.name} ({char.__class__.__name__}):")
        print(f"  HP: {char.get_hp_display()}, MP: {char.get_mp_display()}")
        
        # Тест базовой атаки
        initial_hp = dummy_target.hp
        result = char.basic_attack(dummy_target)
        damage = initial_hp - dummy_target.hp
        print(f"  Базовая атака: {damage} урона")
        dummy_target.hp = 100  # Восстанавливаем
        
        # Тест навыков
        for i, skill in enumerate(char.skills):
            if char.mp >= skill.mp_cost:
                result = char.use_skill(i, char)  # Применяем на себя
                print(f"  Навык {i+1}: {skill.name} - УСПЕХ")
            else:
                print(f"  Навык {i+1}: {skill.name} - НЕДОСТАТОЧНО МАНЫ")

# =============================================================================
# МОДУЛЬНЫЕ ТЕСТЫ С PYTESTS
# =============================================================================

class TestCharacterCreation:
    """Тесты создания персонажей"""
    
    def test_warrior_creation(self):
        """Тест создания Воина"""
        warrior = Warrior("Тестовый Воин")
        assert warrior.name == "Тестовый Воин"
        assert warrior.is_alive == True
        assert warrior.hp > 0
        assert warrior.mp > 0
        assert warrior.strength > 0
        assert len(warrior.skills) == 2
        assert hasattr(warrior, 'inventory')
    
    def test_mage_creation(self):
        """Тест создания Мага"""
        mage = Mage("Тестовый Маг")
        assert mage.name == "Тестовый Маг"
        assert mage.intelligence > 10  # У мага высокий интеллект
        assert len(mage.skills) == 2
    
    def test_healer_creation(self):
        """Тест создания Лекаря"""
        healer = Healer("Тестовый Лекарь")
        assert healer.name == "Тестовый Лекарь"
        assert len(healer.skills) == 2
    
    def test_shapeshifter_creation(self):
        """Тест создания Перевертыша"""
        shapeshifter = Shapeshifter("Тестовый Перевертыш")
        assert shapeshifter.name == "Тестовый Перевертыш"
        assert shapeshifter.transformed == False
        assert len(shapeshifter.skills) == 2

class TestBasicAttacks:
    """Тесты базовых атак"""
    
    def setup_method(self):
        self.attacker = Warrior("Атакующий")
        self.target = Warrior("Цель")
        self.initial_hp = self.target.hp
    
    def test_basic_attack_damage(self):
        """Тест нанесения урона базовой атакой"""
        result = self.attacker.basic_attack(self.target)
        assert self.target.hp < self.initial_hp
        assert "атакует" in result
        assert "урона" in result
    
    def test_basic_attack_crit(self):
        """Тест критического удара (с фиксированным seed)"""
        random.seed(42)  # Фиксируем случайность
        original_agility = self.attacker.agility
        self.attacker.agility = 1000  # Высокая ловкость для гарантированного крита
        
        # Мокаем random.random чтобы всегда возвращать значение меньше crit_chance
        import test_game
        original_random = random.random
        random.random = lambda: 0.001  # Всегда крит
        
        try:
            result = self.attacker.basic_attack(self.target)
            
            # Восстанавливаем
            self.attacker.agility = original_agility
            random.random = original_random
            
            # Проверяем наличие критического урона в результате
            assert "КРИТИЧЕСКИЙ" in result or "критический" in result.lower()
        except:
            # Всегда восстанавливаем даже при ошибке
            self.attacker.agility = original_agility
            random.random = original_random
            raise
    
    def test_attack_on_dead_target(self):
        """Тест атаки на мертвую цель"""
        self.target.hp = 0
        initial_hp = self.target.hp
        result = self.attacker.basic_attack(self.target)
        assert self.target.hp == initial_hp  # HP не должно измениться

class TestSkills:
    """Тесты навыков персонажей"""
    
    def setup_method(self):
        self.user = Mage("Тестовый Маг")
        self.target = Warrior("Цель")
        self.user.mp = 100  # Обеспечиваем достаточно маны
    
    def test_fireball_skill(self):
        """Тест навыка Огненный шар"""
        fireball = Fireball()
        initial_hp = self.target.hp
        
        result = fireball.use(self.user, self.target)
        
        assert self.target.hp < initial_hp
        assert "Огненный шар" in result
        assert self.user.mp == 100 - fireball.mp_cost
    
    def test_heal_skill(self):
        """Тест навыка Лечение"""
        heal = Heal()
        self.target.hp = 50  # Раненая цель
        initial_hp = self.target.hp
        
        result = heal.use(self.user, self.target)
        
        assert self.target.hp > initial_hp
        assert "Лечение" in result
        assert "восстанавливает" in result
    
    def test_insufficient_mana(self):
        """Тест использования навыка без маны"""
        fireball = Fireball()
        self.user.mp = 0  # Нет маны
        
        result = fireball.use(self.user, self.target)
        
        assert "Недостаточно маны" in result
    
    def test_power_strike_skill(self):
        """Тест навыка Мощный удар"""
        power_strike = PowerStrike()
        warrior = Warrior("Воин")
        warrior.mp = 100
        initial_hp = self.target.hp
        
        result = power_strike.use(warrior, self.target)
        
        assert self.target.hp < initial_hp
        assert "Мощный удар" in result
    
    def test_shield_skill(self):
        """Тест навыка Щит"""
        shield = Shield()
        
        result = shield.use(self.user, self.target)
        
        assert "Щит" in result
        assert len(self.target.effects) == 1
        assert isinstance(self.target.effects[0], ShieldEffect)
    
    def test_poison_skill(self):
        """Тест навыка Отравление"""
        poison_skill = PoisonSkill()
        
        result = poison_skill.use(self.user, self.target)
        
        assert "Отравление" in result
        assert len(self.target.effects) == 1
        assert isinstance(self.target.effects[0], Poison)
    
    def test_regeneration_skill(self):
        """Тест навыка Регенерация"""
        regeneration_skill = RegenerationSkill()
        
        result = regeneration_skill.use(self.user, self.target)
        
        assert "Регенерация" in result
        assert len(self.target.effects) == 1
        assert isinstance(self.target.effects[0], Regeneration)

class TestShapeshifterSkills:
    """Тесты специальных навыков Перевертыша"""
    
    def setup_method(self):
        self.shapeshifter = Shapeshifter("Тестовый Перевертыш")
        self.enemy = Mage("Враг")
        self.shapeshifter.mp = 100
        self.enemy.mp = 100
    
    def test_mimic_skill(self):
        """Тест навыка Копирование"""
        mimic = Mimic()
        self.enemy.last_used_skill = Fireball()  # Имитируем использованный навык
        
        result = mimic.use(self.shapeshifter, self.enemy)
        
        assert "копирует" in result.lower()
        assert "навык" in result.lower()
        assert mimic.copied_skill is not None
    
    def test_mimic_no_skill(self):
        """Тест Копирования когда нет навыков для копирования"""
        mimic = Mimic()
        
        result = mimic.use(self.shapeshifter, self.enemy)
        
        assert "не использовал навыки" in result.lower() or "не использовал" in result.lower()
    
    def test_transform_skill(self):
        """Тест навыка Трансформация"""
        transform = Transform()
        original_strength = self.shapeshifter.strength
        
        result = transform.use(self.shapeshifter, self.shapeshifter)
        
        assert "трансформирует" in result.lower()
        assert self.shapeshifter.transformed == True
        assert self.shapeshifter.strength > original_strength
    
    def test_transform_back(self):
        """Тест возврата из трансформации"""
        self.shapeshifter.transformed = True
        self.shapeshifter.original_stats = {
            'strength': 10,
            'agility': 10, 
            'intelligence': 10
        }
        self.shapeshifter.strength = 20
        
        result = self.shapeshifter.transform_back()
        
        assert self.shapeshifter.transformed == False
        assert self.shapeshifter.strength == 10

class TestItems:
    """Тесты предметов"""
    
    def setup_method(self):
        self.user = Warrior("Пользователь")
        self.target = Warrior("Цель")
        self.user.inventory.add_item(HealthPotion())
        self.user.inventory.add_item(ManaPotion())
        self.user.inventory.add_item(StrengthElixir())
        self.user.inventory.add_item(Bomb())
    
    def test_health_potion(self):
        """Тест зелья здоровья"""
        health_potion = HealthPotion()
        self.target.hp = 50
        initial_hp = self.target.hp
        
        result = health_potion.use(self.user, self.target)
        
        assert self.target.hp > initial_hp
        assert "Зелье здоровья" in result
        assert "восстанавливает" in result
    
    def test_mana_potion(self):
        """Тест зелья маны"""
        mana_potion = ManaPotion()
        self.target.mp = 10
        initial_mp = self.target.mp
        
        result = mana_potion.use(self.user, self.target)
        
        assert self.target.mp > initial_mp
        assert "Зелье маны" in result
        assert "восстанавливает" in result
    
    def test_strength_elixir(self):
        """Тест эликсира силы"""
        strength_elixir = StrengthElixir()
        initial_strength = self.target.strength
        
        result = strength_elixir.use(self.user, self.target)
        
        assert len(self.target.effects) == 1
        assert isinstance(self.target.effects[0], StrengthBoost)
        assert "Эликсир силы" in result
    
    def test_bomb_item(self):
        """Тест бомбы"""
        bomb = Bomb()
        targets = [Warrior("Цель1"), Warrior("Цель2")]
        initial_hps = [target.hp for target in targets]
        
        result = bomb.use(self.user, targets)
        
        for i, target in enumerate(targets):
            assert target.hp < initial_hps[i]
        assert "бомба" in result.lower() or "бомбы" in result.lower()

class TestBattleMechanics:
    """Тесты механик боя"""
    
    def setup_method(self):
        self.party = [Warrior("Воин1"), Mage("Маг1")]
        self.boss = Boss("Тестовый Босс", level=3)
        self.battle = Battle(self.party, self.boss)
    
    def test_turn_order(self):
        """Тест порядка ходов"""
        # Увеличиваем ловкость одного персонажа
        self.party[0].agility = 20
        self.party[1].agility = 10
        
        # Используем TurnOrder напрямую, а не через battle
        turn_order = TurnOrder(self.party + [self.boss])
        participants = list(turn_order)
        
        assert len(participants) == 3
        # Проверяем что порядок основан на ловкости
        assert participants[0].agility >= participants[1].agility
    
    def test_victory_conditions(self):
        """Тест условий победы"""
        # Победа группы
        self.boss.hp = 0
        assert self.battle.check_victory() == "party"
        
        # Победа босса
        self.boss.hp = 100
        for char in self.party:
            char.hp = 0
        assert self.battle.check_victory() == "boss"
        
        # Ничья (бой продолжается)
        self.boss.hp = 50
        self.party[0].hp = 50
        assert self.battle.check_victory() is None
    
    def test_effect_application(self):
        """Тест применения эффектов"""
        poison = Poison(2)
        self.party[0].add_effect(poison)
        
        assert len(self.party[0].effects) == 1
        assert self.party[0].effects[0].name == "Яд"
        
        # Тест обновления эффектов
        initial_hp = self.party[0].hp
        self.party[0].update_effects()
        assert self.party[0].hp < initial_hp  # Урон от яда

class TestBossMechanics:
    """Тесты механик босса"""
    
    def setup_method(self):
        self.boss = Boss("Тестовый Босс", level=3)
        self.party = [Warrior("Воин"), Mage("Маг")]
    
    def test_boss_creation(self):
        """Тест создания босса"""
        assert self.boss.name == "Тестовый Босс"
        assert self.boss.level == 3
        assert self.boss.hp > 0
        assert len(self.boss.skills) == 2
        assert hasattr(self.boss, 'strategies')
    
    def test_boss_strategies(self):
        """Тест стратегий босса"""
        # Агрессивная стратегия
        aggressive_result = self.boss.strategies['aggressive'].execute(self.boss, self.party)
        assert aggressive_result is not None
        
        # Защитная стратегия (когда мало HP)
        self.boss.hp = self.boss.max_hp * 0.2
        self.boss.heal_used = False
        self.boss.mp = 100
        defensive_result = self.boss.strategies['defensive'].execute(self.boss, self.party)
        assert defensive_result is not None
    
    def test_boss_take_turn(self):
        """Тест хода босса"""
        result = self.boss.take_turn(self.party)
        assert result is not None

class TestEdgeCases:
    """Тесты граничных случаев"""
    
    def test_character_death(self):
        """Тест смерти персонажа"""
        char = Warrior("Тестовый")
        char.hp = 10
        
        # Наносим смертельный урон
        char.hp = -5
        assert char.is_alive == False
        assert char.hp == 0  # HP не должно быть отрицательным
    
    def test_stat_boundaries(self):
        """Тест границ характеристик"""
        char = Warrior("Тестовый")
        
        # Тест верхней границы
        char.strength = 1000
        assert char.strength <= 50  # Ограничено дескриптором
        
        # Тест нижней границы
        char.hp = -10
        assert char.hp == 0
    
    def test_inventory_limits(self):
        """Тест ограничений инвентаря"""
        char = Warrior("Тестовый")
        
        # Заполняем инвентарь
        for i in range(20):  # Больше максимального размера
            char.inventory.add_item(HealthPotion())
        
        assert len(char.inventory) <= 10  # Не больше максимального размера

# =============================================================================
# ЗАПУСК ТЕСТОВ
# =============================================================================

def run_all_tests():
    """Запуск всех тестов"""
    print("Запуск модульных тестов...")
    
    # Запускаем тесты через pytest программно
    import pytest
    exit_code = pytest.main([__file__, "-v"])
    return exit_code

if __name__ == "__main__":
    # Запуск демо-игры
    #run_demo_game()
    
    # Запуск быстрого теста
    #run_quick_test()
    
    # Запуск модульных тестов
    exit_code = run_all_tests()
    
    print("\n" + "="*50)
    print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО!")
    print("="*50)
    
    # Возвращаем код выхода для CI/CD
    sys.exit(exit_code)