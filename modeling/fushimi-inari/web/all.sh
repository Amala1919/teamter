#!/bin/bash
# The whole light version, one step after the other, one thread. all.sh [shapes] [light] [dusk] [page]; without words: shapes and page, as far as things have changed.
# MOPT = folder with meshopt_simplifier.js (npm meshoptimizer 1.x). THREADS for the baking steps.
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1; W="${*:-shapes page}"; n="nice -n ${NICE:-15}"; set -e
case " $W " in *" shapes "*) $n python3 atlas.py; $n python3 models.py; $n python3 scene.py; $n python3 solid.py; $n python3 surfaces.py; $n python3 walk.py;; esac
case " $W " in *" sky "*) $n python3 film.py;; esac
case " $W " in *" light "*) $n python3 bake.py points; for z in a f; do $n python3 bake.py run day $z ${SPP:-128}; done; $n python3 bake.py finish day;; esac
case " $W " in *" dusk "*) for z in a f; do $n python3 bake.py run dusk $z ${SPP:-192}; done; $n python3 bake.py finish dusk;; esac
case " $W " in *" page "*) $n python3 pack.py ${PACK:-tex=1024 speed=6};; esac
