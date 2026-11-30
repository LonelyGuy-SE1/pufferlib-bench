| backend | family | envs | steps/s | wall (s) | status |
| --- | --- | --- | --- | --- | --- |
| puffer-multiproc | pufferlib | 32 | 18,563 (1.00x) | 10.77 | ok |
| gym-async | gymnasium | 32 | 9,063 (0.49x) | 22.07 | ok |
| sb3-subproc | stable-baselines3 | 32 | 6,290 (0.34x) | 31.80 | ok |
| puffer-serial | pufferlib | 32 | 2,082 (0.11x) | 96.04 | ok |
| sb3-dummy | stable-baselines3 | 32 | 2,080 (0.11x) | 96.15 | ok |
| gym-sync | gymnasium | 32 | 2,080 (0.11x) | 96.16 | ok |
