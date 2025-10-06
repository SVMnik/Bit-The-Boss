# battle.py
import random
import json
from datetime import datetime

class TurnOrder:
    """Итератор для определения порядка ходов"""
    def __init__(self, participants):
        self.participants = sorted(
            [p for p in participants if p.is_alive],
            key=lambda x: x.agility,
            reverse=True
        )
        self.index = 0
    
    def __iter__(self):
        return self
    
    def __next__(self):
        if self.index >= len(self.participants):
            raise StopIteration
        
        participant = self.participants[self.index]
        self.index += 1
        return participant

class LoggerMixin:
    """Миксин для логирования"""
    def __init__(self):
        self.log = []
    
    def add_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log.append(log_entry)
        print(log_entry)

class Battle(LoggerMixin):
    """Класс управления боем"""
    def __init__(self, party, boss):
        super().__init__()
        self.party = party
        self.boss = boss
        self.round = 0
        self.seed = None
        
        # Фразы добивания босса для разных классов
        self.finishing_phrases = {
            'Warrior': [
                "МОЩНЫЙ УДАР! {attacker} вонзает оружие в {boss} с криком 'За короля!'",
                "{attacker} прыгает в воздух и обрушивает всю свою ярость на {boss}!",
                "С оглушительным рёвом {attacker} пронзает {boss}, заставляя его отступить!",
                "{attacker}: 'Это твой конец, чудовище!' - и наносит сокрушительный удар!"
            ],
            'Mage': [
                "МАГИЧЕСКИЙ ВЗРЫВ! {attacker} выпускает сферу чистой энергии в {boss}!",
                "{attacker} произносит древнее заклинание, и {boss} охватывает магическое пламя!",
                "Сферы магии окружают {attacker}, которые сливаются в смертельный луч, поражающий {boss}!",
                "{attacker}: 'Силы магии, уничтожьте этого монстра!'"
            ],
            'Healer': [
                "СВЯТОЙ УДАР! {attacker} призывает божественную силу против {boss}!",
                "{attacker} превращает целительную энергию в оружие света, поражающее {boss}!",
                "Небесный свет обрушивается на {boss} по воле {attacker}!",
                "{attacker}: 'Да осветит свет твой путь в небытие!'"
            ],
            'Shapeshifter': [
                "ФИНАЛЬНАЯ ТРАНСФОРМАЦИЯ! {attacker} принимает форму легендарного зверя и разрывает {boss}!",
                "{attacker} копирует силу {boss} и использует её против него самого!",
                "В ярости {attacker} трансформируется и наносит серию смертельных ударов по {boss}!",
                "{attacker}: 'Посмотрим, как ты справишься с собственной силой!'"
            ]
        }
    
    def set_seed(self, seed=None):
        """Установка seed для повторяемости"""
        self.seed = seed
        if seed is not None:
            # Преобразуем seed в число, если это возможно
            if isinstance(seed, str) and seed.isdigit():
                seed = int(seed)
            random.seed(seed)
    
    def get_finishing_phrase(self, attacker, boss):
        """Получить случайную фразу добивания"""
        class_name = attacker.__class__.__name__
        if class_name in self.finishing_phrases:
            phrases = self.finishing_phrases[class_name]
            phrase = random.choice(phrases)
            return phrase.format(attacker=attacker.name, boss=boss.name)
        return f"{attacker.name} наносит финальный удар по {boss.name}!"
    
    def display_status(self):
        """Отображает статус всех участников боя"""
        print("\n" + "="*50)
        print("СТАТУС БОЯ:")
        print(f"{self.boss.name}: HP {self.boss.get_hp_display()} | MP {self.boss.get_mp_display()}")
        print("-" * 50)
        for char in self.party:
            status = "💀" if not char.is_alive else "❤️"
            print(f"{char.name} {status}: HP {char.get_hp_display()} | MP {char.get_mp_display()}")
        print("="*50)
    
    def check_victory(self):
        if not self.boss.is_alive:
            return "party"
        if all(not char.is_alive for char in self.party):
            return "boss"
        return None
    
    def execute_round(self):
        self.round += 1
        self.add_log(f"\n=== Раунд {self.round} ===")
        self.display_status()  # Показываем статус в начале раунда
        
        for char in self.party + [self.boss]:
            if char.is_alive:
                char.update_effects()
        
        participants = self.party + [self.boss]
        turn_order = TurnOrder(participants)
        
        for participant in turn_order:
            if not participant.is_alive:
                continue
            
            self.add_log(f"\nХод {participant.name}:")
            
            if participant == self.boss:
                result = self.boss.take_turn(self.party)
                self.add_log(result)
            else:
                self.player_turn(participant)
            
            # Показываем обновленный статус после хода
            self.display_status()
            
            victory = self.check_victory()
            if victory:
                return victory
        
        return None
    
    def player_turn(self, character):
        """Обработка хода игрока"""
        while True:
            print(f"\n{character.name}: HP {character.get_hp_display()} | MP {character.get_mp_display()}")
            print("1. Базовая атака")
            print("2. Использовать навык")
            print("3. Использовать предмет")
            print("4. Сохранить игру")
            
            try:
                choice = int(input("Выберите действие: "))
                
                if choice == 1:
                    target = self.choose_target()
                    if target:
                        # Проверяем, будет ли это добивающий удар по боссу
                        if target == self.boss and target.hp > 0:
                            current_boss_hp = target.hp
                            result = character.basic_attack(target)
                            
                            # Если босс умер от этой атаки
                            if not target.is_alive and current_boss_hp > 0:
                                finishing_phrase = self.get_finishing_phrase(character, self.boss)
                                self.add_log("💥 " + finishing_phrase)
                            
                            self.add_log(result)
                        else:
                            result = character.basic_attack(target)
                            self.add_log(result)
                        break
                    else:
                        print("Нет доступных целей!")
                elif choice == 2:
                    if character.skills:
                        skill_index = self.choose_skill(character)
                        if skill_index is not None:
                            # Проверяем, требует ли навык выбора цели
                            skill = character.skills[skill_index]
                            skill_name = getattr(skill, 'name', 'Неизвестный навык')
                            
                            # Навыки, которые применяются только на себя
                            self_target_skills = ['Трансформация', 'Щит']
                            
                            if skill_name in self_target_skills:
                                # Применяем навык на себя без выбора цели
                                result = character.use_skill(skill_index, character)
                                self.add_log(result)
                                break
                            else:
                                # Обычные навыки требуют выбора цели
                                target = self.choose_target()
                                if target:
                                    # Проверяем, будет ли это добивающий удар по боссу
                                    if target == self.boss and target.hp > 0:
                                        current_boss_hp = target.hp
                                        result = character.use_skill(skill_index, target)
                                        
                                        # Если босс умер от этого навыка
                                        if not target.is_alive and current_boss_hp > 0:
                                            finishing_phrase = self.get_finishing_phrase(character, self.boss)
                                            self.add_log("💥 " + finishing_phrase)
                                        
                                        self.add_log(result)
                                    else:
                                        result = character.use_skill(skill_index, target)
                                        self.add_log(result)
                                    break
                                else:
                                    print("Нет доступных целей!")
                        else:
                            continue  # Пользователь выбрал "Назад"
                    else:
                        print("Нет доступных навыков!")
                elif choice == 3:
                    if hasattr(character, 'inventory') and character.inventory and len(character.inventory) > 0:
                        if self.use_item(character):
                            break
                        else:
                            continue  # Пользователь выбрал "Назад"
                    else:
                        print("Инвентарь пуст!")
                elif choice == 4:
                    self.save_state('battle_save.json')
                    print("Игра сохранена в файле 'battle_save.json'!")
                    continue  # Продолжаем ход после сохранения
                else:
                    print("Неверный выбор!")
            
            except (ValueError, IndexError):
                print("Неверный ввод!")
    
    def use_item(self, character):
        """Использование предмета из инвентаря"""
        while True:
            print("\n" + character.inventory.display())
            print(f"{len(character.inventory) + 1}. Назад")
            
            try:
                choice = int(input("Выберите предмет: ")) - 1
                
                if choice == len(character.inventory):
                    return False  # Назад
                
                if 0 <= choice < len(character.inventory):
                    item = character.inventory.get_item(choice)
                    
                    # Безопасная проверка типа предмета
                    item_class_name = item.__class__.__name__
                    
                    if item_class_name == 'Bomb':
                        # Бомба поражает всех врагов
                        if character in self.party:
                            targets = [t for t in [self.boss] if t.is_alive]
                        else:
                            targets = [t for t in self.party if t.is_alive]
                        
                        if not targets:
                            print("Нет живых целей для бомбы!")
                            continue
                        
                        # Проверяем, будет ли это добивающий удар по боссу
                        boss_target = self.boss if self.boss in targets else None
                        current_boss_hp = boss_target.hp if boss_target and boss_target.is_alive else None
                        
                        result = item.use(character, targets)
                        character.inventory.remove_item(item)
                        
                        # Если босс умер от бомбы
                        if boss_target and not boss_target.is_alive and current_boss_hp and current_boss_hp > 0:
                            finishing_phrase = self.get_finishing_phrase(character, self.boss)
                            self.add_log("💣 " + finishing_phrase)
                        
                        self.add_log(result)
                        return True
                    else:
                        # Обычные предметы требуют выбора цели
                        target = self.choose_target()
                        if target and target.is_alive:
                            result = item.use(character, target)
                            character.inventory.remove_item(item)
                            self.add_log(result)
                            return True
                        else:
                            print("Нельзя использовать предмет на мертвую цель!")
                else:
                    print("Неверный выбор предмета!")
            
            except (ValueError, IndexError):
                print("Неверный ввод!")
    
    def choose_target(self):
        """Выбор цели"""
        print("\nВыберите цель:")
        targets = [t for t in ([self.boss] + self.party) if t.is_alive]
        
        if not targets:
            return None
        
        for i, target in enumerate(targets):
            status = "💀" if not target.is_alive else "❤️"
            print(f"{i + 1}. {target.name} {status}: HP {target.get_hp_display()} | MP {target.get_mp_display()}")
        
        try:
            choice = int(input("Номер цели: ")) - 1
            if 0 <= choice < len(targets):
                return targets[choice]
            else:
                return targets[0] if targets else None
        except (ValueError, IndexError):
            return targets[0] if targets else None
    
    def choose_skill(self, character):
        """Выбор навыка"""
        print(f"\nВыберите навык (MP: {character.get_mp_display()}):")
        for i, skill in enumerate(character.skills):
            skill_name = getattr(skill, 'name', 'Неизвестный навык')
            mp_cost = getattr(skill, 'mp_cost', 0)
            can_use = character.mp >= mp_cost
            status = "✅" if can_use else "❌"
            
            # Добавляем описание для навыков, которые применяются на себя
            if skill_name in ['Трансформация', 'Щит']:
                print(f"{i + 1}. {skill_name} (применяется на себя) (MP: {mp_cost}) {status}")
            else:
                print(f"{i + 1}. {skill_name} (MP: {mp_cost}) {status}")
        
        print(f"{len(character.skills) + 1}. Назад")
        
        try:
            choice = int(input("Номер навыка: ")) - 1
            if 0 <= choice < len(character.skills):
                return choice
            elif choice == len(character.skills):
                return None  # Назад
            else:
                return 0
        except (ValueError, IndexError):
            return 0
    
    def save_state(self, filename):
        """Сохранение состояния боя"""
        state = {
            'round': self.round,
            'party': [
                {
                    'name': char.name,
                    'hp': char.hp,
                    'max_hp': char.max_hp,
                    'mp': char.mp,
                    'max_mp': char.max_mp,
                    'class': char.__class__.__name__
                }
                for char in self.party
            ],
            'boss': {
                'name': self.boss.name,
                'hp': self.boss.hp,
                'max_hp': self.boss.max_hp,
                'mp': self.boss.mp,
                'max_mp': self.boss.max_mp
            },
            'log': self.log
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    
    def load_state(self, filename):
        """Загрузка состояния боя"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                state = json.load(f)
            return state
        except FileNotFoundError:
            return None