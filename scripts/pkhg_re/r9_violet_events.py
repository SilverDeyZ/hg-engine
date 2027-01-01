"""Exact R9 ordinary-Violet object delta, shared by cumulative QA tests."""
# Object row indices: id, sprite, motion, trainer, flag, script, facing,
# param0/1/2, x/z range, x/z coordinate, height. Only ordinary NPC fields.
# For existing rows, ID/trainer/flag/script/parameters/height stay exact.
UPDATES={
    70:{
        0:(346,0,0,0,0,490,277),
        1:(330,5,1,1,0,487,254),
        3:(331,0,0,0,0,478,264),
        4:(344,0,3,0,0,463,260),
        11:(40,0,3,0,0,506,268),
        12:(316,0,3,0,0,479,243),
    },
    152:{0:(330,5,2,1,0,7,4),1:(346,0,2,0,0,11,9)},
    153:{0:(326,5,2,1,0,12,14),2:(319,0,3,0,0,2,15)},
}
SPRITES={154:{1:319,2:315}}
ADDED={
    70:[
        (14,50,0,0,0,16,1,0,0,0,0,0,490,265,0),
        (15,325,0,0,0,17,3,0,0,0,0,0,467,263,0),
    ],
    155:[
        (3,328,0,0,0,5,3,0,0,0,0,0,2,5,0),
    ],
}
FIELDS=(1,2,6,10,11,12,13)


def apply(event, rows):
    """Apply exact approved sprite/movement/coord fields to existing rows."""
    out=[]
    for row in rows:
        x=list(row)
        if row[0] in UPDATES.get(event,{}):
            for idx,value in zip(FIELDS,UPDATES[event][row[0]]):
                x[idx]=value
        if row[0] in SPRITES.get(event,{}):
            x[1]=SPRITES[event][row[0]]
        out.append(tuple(x))
    for row in ADDED.get(event,[]):
        assert row[0] not in {r[0] for r in out}
        out.append(row)
    return out
