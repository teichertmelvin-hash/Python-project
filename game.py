# game.py
import random
import pygame
from assets import load_images

MAX_ENERGY = 5


SKILL_EVENTS = [
    {
        "id": "library_group",
        "text": "You run into a study group at the HFU library.",
        "requirements": {"social": 3, "energy": 1},
        "on_success": {
            "knowledge": 2, "social": 1, "energy": -1,
            "message": "You join in... (+2 KNOW, +1 SOC, -1 NRG)"
        },
        "on_failure": {
            "knowledge": -1, "social": 0, "energy": -1,
            "message": "You feel too awkward... (-1 KNOW, -1 NRG)"
        },
    },
    
]


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 28)
        self.big_font = pygame.font.SysFont(None, 36)
        
        
        self.images = load_images()
        self.current_image = None
        
        
        self.day = 1
        self.max_days = 5
        self.social = 0
        self.knowledge = 0
        self.energy = MAX_ENERGY

        self.phase = "morning"
        self.morning_actions_taken = 0
        self.selected = 0
        self.message = ""

        
        self.update_image_state("start")

    def update_image_state(self, specific_image_key=None):
        """
        Zentralisierte Logik für den Bildwechsel.
        Priorität: 
        1. Spezifisches Event (wenn angegeben)
        2. Spielphase (Morning/Day/Evening)
        """
        
        if specific_image_key and specific_image_key in self.images:
            self.current_image = self.images[specific_image_key]
            return

        
        if self.phase in self.images:
            self.current_image = self.images[self.phase]
        else:
            
            self.current_image = None

    def update(self):
        pass

    def handle_event(self, event):
        if self.phase in ("exam", "game_over"):
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                self.__init__(self.screen) 
            return

        if event.type == pygame.KEYDOWN:
            options = self.get_options()
            if event.key == pygame.K_UP:
                self.selected = max(0, self.selected - 1)
            elif event.key == pygame.K_DOWN:
                self.selected = min(len(options) - 1, self.selected + 1)
            elif event.key == pygame.K_RETURN:
                if options:
                    self.apply_choice(self.selected)

    def get_options(self):
        if self.phase == "morning":
            return ["Sleep in (+1 NRG)", "Check social media (+1 SOC)", "Make coffee (+1 NRG)", "Go over notes (+1 KNOW)"]
        elif self.phase == "day":
            opts = ["Skip the day (go to evening)"]
            if self.energy >= 2: opts.append("Attend class (-2 NRG, +2 KNOW)")
            if self.energy >= 1: 
                opts.append("Go to the library (-1 NRG, +1 KNOW)")
                opts.append("Hang out with friends (-1 NRG, +1 SOC)")
            return opts
        elif self.phase == "evening":
            return ["Study (+2 KNOW, -1 NRG)", "Socialize (+2 SOC, -1 NRG)", "Sleep early (+2 NRG)"]
        return []

    def apply_choice(self, index):
        self.message = ""
        if self.phase == "morning":
            self.apply_morning_choice(index)
        elif self.phase == "day":
            self.apply_day_choice(index)
        elif self.phase == "evening":
            self.apply_evening_choice(index)
        self.clamp_stats()

    def apply_morning_choice(self, index):
        
        if index == 0: self.energy += 1; self.message = "You slept in."
        elif index == 1: self.social += 1; self.message = "Social media check."
        elif index == 2: self.energy += 1; self.message = "Coffee acquired."
        elif index == 3: self.knowledge += 1; self.message = "Notes reviewed."

        self.morning_actions_taken += 1
        if self.morning_actions_taken >= 2:
            self.phase = "day"
            self.selected = 0
            self.trigger_random_event("morning_to_day")
            self.message += " Time to go to HFU."
            
            self.update_image_state()

    def apply_day_choice(self, index):
        options = self.get_options()
        label = options[index]
        moved_to_evening = False

        if label.startswith("Skip"):
            self.phase = "evening"
            moved_to_evening = True
            self.message = "Easy day."
        elif "Attend class" in label:
            self.energy -= 3; self.knowledge += 2
            self.message = "Lecture attended."
        elif "library" in label:
            self.energy -= 1; self.knowledge += 1
            self.message = "Library study."
        elif "friends" in label:
            self.energy -= 1; self.social += 1
            self.message = "Friends time."

        if self.energy <= 0:
            self.energy = 0
            self.phase = "evening"
            moved_to_evening = True
            self.message += " Exhausted."

        if moved_to_evening:
            self.selected = 0
            self.trigger_random_event("day_to_evening")
            
            self.update_image_state()

    def apply_evening_choice(self, index):
        
        if index == 0: # Study
            if self.energy >= 1: self.energy -= 1; self.knowledge += 2
        elif index == 1: # Social
            if self.energy >= 1: self.energy -= 1; self.social += 2
        elif index == 2: # Sleep
            self.energy += 2
        
        self.end_of_day()

    def end_of_day(self):
        self.energy += 3
        if self.energy > MAX_ENERGY: self.energy = MAX_ENERGY
        self.day += 1
        self.morning_actions_taken = 0
        self.selected = 0

        if self.day > self.max_days:
            self.start_exam()
        else:
            self.phase = "morning"
            self.message += " New day."
            
            self.update_image_state()

    def trigger_random_event(self, transition_tag):
        event = random.choice(SKILL_EVENTS)
        self.resolve_skill_event(event)

    def resolve_skill_event(self, event):
       
        text = event["text"]
        outcome = event["on_success"] 
        self.message = text + " " + outcome["message"]
        
        
        if event["id"] in self.images:
            self.update_image_state(specific_image_key=event["id"])
        
        self.clamp_stats()

    def start_exam(self):
        self.phase = "exam"
        
        
        if self.knowledge >= 10:
            self.message = "Exam result: PASS. You survived! (Enter to restart)"
            self.update_image_state("exam_pass") 
        else:
            self.message = "Exam result: FAIL. Not enough knowledge. (Enter to restart)"
            self.update_image_state("exam_fail") 
            
        self.selected = 0

    def clamp_stats(self):
        if self.energy > MAX_ENERGY: self.energy = MAX_ENERGY
        if self.energy < 0: self.energy = 0

    def draw_wrapped_text(self, text, x, y, max_width, color):
       
        if not text: return y
        words = text.split(" ")
        line = ""
        for word in words:
            test_line = line + (" " if line else "") + word
            width, _ = self.font.size(test_line)
            if width > max_width and line:
                self.screen.blit(self.font.render(line, True, color), (x, y))
                y += self.font.get_height() + 4
                line = word
            else:
                line = test_line
        if line:
            self.screen.blit(self.font.render(line, True, color), (x, y))
            y += self.font.get_height() + 4
        return y

    def draw(self):
        self.screen.fill((20, 20, 40))

       
        if self.current_image:
            
            img_x = self.screen.get_width() - self.current_image.get_width() - 20
            img_y = 20 
            self.screen.blit(self.current_image, (img_x, img_y))

        
        header = f"Day {self.day}/{self.max_days} - Phase: {self.phase.capitalize()}"
        self.screen.blit(self.big_font.render(header, True, (255, 255, 255)), (20, 10))

        stats = f"SOC: {self.social}  KNOW: {self.knowledge}  NRG: {self.energy}/{MAX_ENERGY}"
        self.screen.blit(self.font.render(stats, True, (220, 220, 220)), (20, 50))

        y = 90
        
        if self.message:
             y = self.draw_wrapped_text(self.message, 20, y, 450, (200, 200, 0))

        if self.phase in ("exam", "game_over"):
            return

        options = self.get_options()
        for i, label in enumerate(options):
            color = (255, 200, 200) if i == self.selected else (200, 200, 200)
            self.screen.blit(self.font.render(label, True, color), (20, y + i * 30))