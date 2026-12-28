"""Straight look at the outer side of a truck wheel for the turning wheels of the film -> tex/wheel.exr"""
import sys; sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/world"]
import craft; from kit3d import *; import bpy
reset(); craft.wheel(craft.mats(), 1); world_gradient("#e8eef2", "#ffffff", "#c8c0b4", .9); sun(Vector((-.8, .1, -.45)).normalized(), 1.6, "#fff6e6", 20.0)
cycles(720, 720, 48, 4, 2, 3, 2); d = 30.0; set_cam(dict(loc=(d, 0, 0), target=(0, 0, 0), lens=36.0 * (d - .2) / (2 * craft.WR * 1.06), roll=0)).data.clip_end = 100; plate("/home/claude/jet/sub/tex/wheel.exr", transparent=True); print("WHEELDONE")
