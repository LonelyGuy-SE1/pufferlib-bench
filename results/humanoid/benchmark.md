| backend | family | envs | steps/s | wall (s) | status |
| --- | --- | --- | --- | --- | --- |
| puffer-multiproc | pufferlib | 32 | 10,956 (1.00x) | 9.13 | ok |
| gym-async | gymnasium | 32 | 10,069 (0.92x) | 9.93 | ok |
| sb3-subproc | stable-baselines3 | 32 | 9,905 (0.90x) | 10.10 | ok |
| puffer-serial | pufferlib | 32 | 1,588 (0.14x) | 62.97 | ok |
| gym-sync | gymnasium | 32 | 1,521 (0.14x) | 65.75 | ok |
| sb3-dummy | stable-baselines3 | 32 | 1,507 (0.14x) | 66.36 | ok |
