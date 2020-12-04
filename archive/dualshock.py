import pygame

pygame.init()
button_mapping = {
                    0 : "X",
                    1 : "CIRCLE",
                    2 : "TRIANGLE",
                    3 : "SQUARE",
                    4 : "L1",
                    5 : "R1",
                    6 : "L2",
                    7 : "R2",
                    8 : "SHARE",
                    9 : "OPTIONS",
                    10 : "PS4 ON BUTTON",
                    11 : "LEFT ANALOG PRESS",
                    12 : "RIGHT ANALOG PRESS"
                 }

j = pygame.joystick.Joystick(0)
j.init()

while True:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.JOYAXISMOTION:
            print(event.dict, event.joy, event.axis, event.value)
        elif event.type == pygame.JOYBALLMOTION:
            print(event.dict, event.joy, event.ball, event.rel)
        elif event.type == pygame.JOYBUTTONDOWN:
            print(event.dict, event.joy, event.button, 'pressed')
        elif event.type == pygame.JOYBUTTONUP:
            print(event.dict, event.joy, event.button, 'released')
        elif event.type == pygame.JOYHATMOTION:
            print(event.dict, event.joy, event.hat, event.value)
