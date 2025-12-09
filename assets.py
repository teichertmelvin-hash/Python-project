import pygame
import os

TARGET_SIZE = (300, 200)

def create_placeholder(color, text):
    surface = pygame.Surface(TARGET_SIZE)
    surface.fill(color)
    try:
        font = pygame.font.SysFont(None, 24)
        text_surf = font.render(text, True, (0, 0, 0))
        surface.blit(text_surf, (10, 10))
    except:
        pass
    return surface

def load_images():
    images = {}
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_path, "visual assets")
    
    file_mapping = {
        "start": "start.png",
        "morning": "morning.png",
        "day": "day.png",
        "evening": "evening.png",
        "exam_pass": "exam_pass.png", 
        "exam_fail": "exam_fail.png",
        "library_group": "library_group.png",
        "bullying_incident": "bullying_incident.png",
    }

    for key, filename in file_mapping.items():
        full_path = os.path.join(assets_dir, filename)
        
        try:
            if not os.path.exists(full_path):
                print(f"[FEHLT] {filename}")
                images[key] = create_placeholder((100, 100, 100), key)
            else:
                loaded_img = pygame.image.load(full_path).convert_alpha()
                scaled_img = pygame.transform.scale(loaded_img, TARGET_SIZE)
                images[key] = scaled_img
                print(f"[OK] {filename}")
                
        except Exception as e:
            print(f"[ERROR] {filename}: {e}")
            images[key] = create_placeholder((255, 0, 0), "ERROR")

    return images