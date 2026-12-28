"""One table with the measurements of every four-legged figure (side view x, z in metres). Everything else is computed from it."""
NAMES='root hips spine chest head jaw sailA sailB flapL flapR armL foreL pawL bladeL thighL shinL hockL armR foreR pawR bladeR thighR shinR hockR neck1 neck2 toesFL toesFR toesHL toesHR tail1 tail2 earL earR mouth'.split()
PAR=dict(hips='root',spine='hips',chest='spine',neck1='chest',neck2='neck1',head='neck2',jaw='head',mouth='head',earL='head',earR='head',sailA='chest',sailB='sailA',flapL='spine',flapR='spine',tail1='hips',tail2='tail1')
for s in 'LR': PAR.update({'blade'+s:'chest','arm'+s:'blade'+s,'fore'+s:'arm'+s,'paw'+s:'fore'+s,'toesF'+s:'paw'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'hock'+s:'shin'+s,'toesH'+s:'hock'+s})
# the first lines of each entry are the figure thread's measurements; swing (degrees the shoulder blade turns), girth, skull and taillen are for the test body and the cloth
SPECIES=dict(
 hyena=dict(hips=(-.62,.80),spine=(-.25,.98),chest=(.20,1.12),neck1=(.42,1.14),neck2=(.66,1.10),head=(.88,1.06),nose=(1.20,.94),blade=(.22,1.24),arm=(.40,.86),fore=(.22,.60),paw=(.26,.20),toesF=(.32,.05),thigh=(-.60,.76),shin=(-.42,.48),hock=(-.74,.26),toesH=(-.62,.05),wf=.17,wh=.14,tail=(-.80,.78),
  swing=20,girth=.27,rump=.19,skull=.125,taillen=.36,limb=.062,neckr=.19,ear=.13),
 wolf=dict(hips=(-.72,1.02),spine=(-.30,1.08),chest=(.22,1.08),neck1=(.44,1.16),neck2=(.62,1.26),head=(.80,1.34),nose=(1.14,1.24),blade=(.22,1.18),arm=(.42,.84),fore=(.20,.62),paw=(.26,.20),toesF=(.33,.05),thigh=(-.70,.96),shin=(-.48,.60),hock=(-.86,.33),toesH=(-.72,.05),wf=.12,wh=.12,tail=(-.90,.98),
  swing=22,girth=.25,rump=.18,skull=.115,taillen=.62,limb=.055,neckr=.17,ear=.12),
 bear=dict(hips=(-.80,1.20),spine=(-.30,1.30),chest=(.32,1.40),neck1=(.62,1.36),neck2=(.88,1.30),head=(1.10,1.26),nose=(1.52,1.08),blade=(.34,1.56),arm=(.58,1.02),fore=(.34,.66),paw=(.38,.18),toesF=(.54,.06),thigh=(-.78,1.10),shin=(-.56,.60),hock=(-.84,.16),toesH=(-.60,.06),wf=.27,wh=.25,tail=(-1.02,1.16),
  swing=17,girth=.44,rump=.38,skull=.18,taillen=.14,limb=.12,neckr=.29,ear=.08),
 ox=dict(hips=(-.78,1.10),spine=(-.30,1.16),chest=(.32,1.30),neck1=(.62,1.32),neck2=(.80,1.34),head=(.95,1.34),nose=(1.43,.82),blade=(.42,1.50),arm=(.36,.82),fore=(.41,.42),paw=(.385,.16),toesF=(.45,.05),thigh=(-.80,.96),shin=(-.66,.70),hock=(-.90,.43),toesH=(-.79,.05),wf=.275,wh=.275,tail=(-1.10,1.18),
  swing=15,girth=.46,rump=.42,skull=.19,taillen=.3,limb=.09,neckr=.34,ear=.08),
 tentox=dict(hips=(-.78,1.12),spine=(-.30,1.18),chest=(.32,1.32),neck1=(.62,1.46),neck2=(.80,1.52),head=(.94,1.54),nose=(1.50,1.02),blade=(.42,1.55),arm=(.36,.82),fore=(.41,.42),paw=(.385,.16),toesF=(.45,.05),thigh=(-.80,.96),shin=(-.66,.70),hock=(-.90,.43),toesH=(-.79,.05),wf=.275,wh=.275,tail=(-1.14,1.24),swing=12,girth=.50,rump=.46,skull=.19,taillen=.45,limb=.10,neckr=.36,ear=.08))
