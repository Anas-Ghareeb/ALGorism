# Maze Solver (BFS vs DFS)

```bash
python maze_solver.py                                   # يولّد متاهة ويقارن BFS و DFS
python maze_solver.py --size 31 61 --seed 7 --png out.png --gif out.gif
python maze_solver.py --load maze.txt                   # '#' جدار، S بداية، G هدف
python -m unittest -v                                   # الاختبارات
pip install -r requirements.txt                         # فقط لو عايز --png أو --gif
```

- **BFS** (queue): دايمًا أقصر مسار.
- **DFS** (stack): أي مسار، غالبًا أطول. لو `--loops 0` المتاهة بتبقى ليها مسار واحد فقط والاتنين بيتساووا.
