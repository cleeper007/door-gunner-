# bk.sh <res>: both atlases at once, then pack
rm -f low_head.npz low_body.npz
for g in head body; do timeout 580 v/bin/python bake.py $1 $g > bk_$g.log 2>&1 & done; wait
grep -h "verts\|Error" bk_head.log bk_body.log; v/bin/python pack.py | tail -3; v/bin/python uvprev.py
