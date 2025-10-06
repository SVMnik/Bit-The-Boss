from characters import Warrior, Mage, Healer, Shapeshifter, Boss
from battle import Battle
from items import HealthPotion, ManaPotion, StrengthElixir, Bomb
import json
import random

def create_party():
    """Создание группы персонажей"""
    party = []
    classes = {
        '1': ('Воин - Высокое здоровье и сила. Фокус на физический урон и выживаемость', Warrior),
        '2': ('Маг - Высокий интеллект и мана. Фокус на магический урон', Mage),
        '3': ('Лекарь - Баланс характеристик. Фокус на лечение и поддержку команды', Healer),
        '4': ('Перевертыш - Сбалансированные характеристики. Фокус на адаптацию и усиление', Shapeshifter)
    }
    
    print("Создание группы (3-4 персонажа):")
    
    for i in range(3):
        print(f"\nПерсонаж {i + 1}:")
        for key, (name, _) in classes.items():
            print(f"{key}. {name}")
        
        while True:
            choice = input("Выберите класс: ")
            if choice in classes:
                char_name = input("Введите имя: ")
                char_class = classes[choice][1]
                character = char_class(char_name)
                
                # Добавляем стартовые предметы
                character.inventory.add_item(HealthPotion())
                character.inventory.add_item(ManaPotion())
                if isinstance(character, Warrior):
                    character.inventory.add_item(StrengthElixir())
                elif isinstance(character, Mage):
                    character.inventory.add_item(Bomb())
                elif isinstance(character, Healer):
                    character.inventory.add_item(HealthPotion())
                elif isinstance(character, Shapeshifter):
                    character.inventory.add_item(HealthPotion())
                    character.inventory.add_item(ManaPotion())
                
                party.append(character)
                break
            else:
                print("Неверный выбор!")
    
    # Добавляем четвертого персонажа по желанию
    add_fourth = input("\nДобавить четвертого персонажа? (y/n): ").lower()
    if add_fourth == 'y':
        print("\nПерсонаж 4:")
        for key, (name, _) in classes.items():
            print(f"{key}. {name}")
        
        while True:
            choice = input("Выберите класс: ")
            if choice in classes:
                char_name = input("Введите имя: ")
                char_class = classes[choice][1]
                character = char_class(char_name)
                
                character.inventory.add_item(HealthPotion())
                character.inventory.add_item(ManaPotion())
                if isinstance(character, Warrior):
                    character.inventory.add_item(StrengthElixir())
                elif isinstance(character, Mage):
                    character.inventory.add_item(Bomb())
                elif isinstance(character, Healer):
                    character.inventory.add_item(HealthPotion())
                elif isinstance(character, Shapeshifter):
                    character.inventory.add_item(HealthPotion())
                    character.inventory.add_item(ManaPotion())
                
                party.append(character)
                break
            else:
                print("Неверный выбор!")
    
    return party

def choose_difficulty():
    """Выбор сложности игры"""
    print("\nВыберите сложность:")
    print("1. Легкая 😊 ")
    print("2. Средняя 😐 ") 
    print("3. Сложная 😫 ")
    
    while True:
        choice = input("Ваш выбор: ")
        if choice in ['1', '2', '3']:
            levels = {'1': 3, '2': 5, '3': 7}
            return levels[choice]
        else:
            print("Неверный выбор!")

def load_game():
    """Загрузка сохраненной игры"""
    try:
        with open('battle_save.json', 'r', encoding='utf-8') as f:
            state = json.load(f)
        return state
    except FileNotFoundError:
        print("Сохранение не найдено!")
        return None

def main():
    print("=== Bit The Boss ===")
    print("\n=== Будьте бдительны!!! Смотрите, кого выбираете за цель, можно атаковать и лечить как своих персонажей, так и босса 🤡 ===")
    
    # Выбор начала игры
    print("\nВыберите вариант начала:")
    print("1. Начать новую игру")
    print("2. Загрузить сохранение")
    
    while True:
        choice = input("Ваш выбор: ")
        if choice == '1':
            # Новая игра
            use_seed = input("\nИспользовать seed для повторяемости? (y/n): ").lower()
            seed = None
            if use_seed == 'y':
                seed_input = input("Введите seed (или оставьте пустым для случайного): ")
                seed = seed_input if seed_input.strip() else None
                if seed:
                    try:
                        # Преобразуем seed в число, если это возможно
                        seed = int(seed) if seed.isdigit() else seed
                    except:
                        pass
            
            difficulty = choose_difficulty()
            party = create_party()
            boss = Boss("Дракон", difficulty)
            
            battle = Battle(party, boss)
            if seed is not None:
                battle.set_seed(seed)
                print(f"Установлен seed: {seed}")
            break
        
        elif choice == '2':
            # Загрузка сохранения
            state = load_game()
            if state:
                # Восстанавливаем состояние из сохранения
                party = []
                for char_data in state['party']:
                    class_name = char_data['class']
                    if class_name == 'Warrior':
                        char = Warrior(char_data['name'])
                    elif class_name == 'Mage':
                        char = Mage(char_data['name'])
                    elif class_name == 'Healer':
                        char = Healer(char_data['name'])
                    elif class_name == 'Shapeshifter':
                        char = Shapeshifter(char_data['name'])
                    else:
                        continue
                    
                    char.hp = char_data['hp']
                    char._max_hp = char_data['max_hp']
                    char.mp = char_data['mp']
                    char._max_mp = char_data['max_mp']
                    party.append(char)
                
                boss_data = state['boss']
                boss = Boss(boss_data['name'])
                boss.hp = boss_data['hp']
                boss._max_hp = boss_data['max_hp']
                boss.mp = boss_data['mp']
                boss._max_mp = boss_data['max_mp']
                
                # Восстанавливаем уровень босса из его характеристик
                boss.level = max(1, int((boss._max_hp - 200) / 30))
                
                battle = Battle(party, boss)
                battle.round = state['round']
                battle.log = state['log']
                
                print("Игра загружена!")
                break
            else:
                print("Не удалось загрузить сохранение!")
                continue
        else:
            print("Неверный выбор!")
    
    print(f"\nБитва начинается! Ваша группа против {boss.name}!")
    print(f"Сложность: Уровень {boss.level}")
    print(f"{boss.name}: HP {boss.get_hp_display()} | MP {boss.get_mp_display()}")
    print("\nВаша группа:")
    for char in party:
        print(f"- {char.name}: HP {char.get_hp_display()} | MP {char.get_mp_display()}")
    
    if battle.seed is not None:
        print(f"Seed: {battle.seed}")
    
    # Основной цикл боя
    while True:
        result = battle.execute_round()
        
        if result == "party":
            print("\n🎉 ПОБЕДА! Вы победили босса!")
            break
        elif result == "boss":
            print("\n💀 ПОРАЖЕНИЕ! Все персонажи погибли!")
            break

if __name__ == "__main__":
    main()