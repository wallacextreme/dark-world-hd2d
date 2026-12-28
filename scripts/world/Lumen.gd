extends "res://scripts/world/DistrictDetails.gd"

# Frame the work area, keeping the door wall and centre aisle open.
const WORKS := {
	"InteriorInn":["OakBrace",3.74,-2.13,"ffb660"],
	"InteriorLibrary":["ChapelBrace",3.12,-2.61,"97c9ff"],
	"InteriorBlacksmith":["CopperBrace",3.69,-2.02,"ff854a"],
	"CopperMill":["CopperBrace",2.81,-2.47,"65cffa"],
	"GrainMill":["OakBrace",2.67,-2.67,"ffbe6a"],
	"GreenHouse":["PearlBrace",3.23,-1.88,"a6ffe1"],
	"DyeHouse":["OakBrace",3.44,-2.04,"ff97bc"],
	"ClockHouse":["CopperBrace",2.85,-2.33,"ffd077"],
	"PilotHouse":["OakBrace",3.12,-2.43,"79ccea"],
	"SnowInn":["IceBrace",3.66,-2.17,"84baff"],
	"StarHall":["ChapelBrace",3.42,-2.29,"90a5ff"],
	"WeaverHouse":["PearlBrace",3.36,-2.26,"ffce92"],
	"WinterGarden":["PearlBrace",2.71,-2.16,"82ecfb"]
}

func bays(key:String,x:float,z:float,w:float,k:float) -> void:
	for s in [-1,1]:
		var post:=put(key,x+s*w,0,z,k,PI if s>0 else 0.)
		post.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func place(key:String,tower:bool,accented:bool) -> void:
	if WORKS.has(key):
		var a:Array=WORKS[key]
		var hue:=Color(a[3])
		bays(a[0],0,a[2],a[1],1.)
		var side := -1. if key=="InteriorBlacksmith" else 1.
		var cold:=hue.b>hue.r
		put("TideWindow" if cold else "DawnWindow",side*5.14,.63,1.27,.89,-side*PI*.5)
		lamp(side*4.48,1.94,1.26,hue,1.42,5.89)
		lamp(-side*3.66,2.26,-1.55,Color("#89aef6" if not cold else "#ffb673"),.88,4.73)
		return
	match key:
		"OutskirtsRoad":
			for i in 4:
				var x:float=-12.+i*13.
				put("SpireRow",x,-1.32,-10.85,1.04,.1*sin(i)).visibility_range_end=46.
				bays("OakBrace",x,-4.82,2.74,.91)
				lamp(x-2.37,2.72,-3.7,Color("#ffc980"),2.11,6.4)
		"MagitekRuins":
			for i in 5:
				bays("CopperBrace",0,11.51-i*7.1,3.46,1.23)
				lamp(3.22 if i%2 else -3.22,2.06,12.1-i*7.1,Color("#58c4ff"),1.63,5.)
		"ColosseumArena":
			for j in 3:
				bays("ChapelBrace",(j-1)*5.9,-5.02,2.65,1.34)
			for s in [-1,1]:
				bays("ChapelBrace",s*8.36,2.8,1.39,.89)
				lamp(s*6.73,2.23,3.48,Color("#ffb659"),2.,5.29)
		"TerroSanctuary":
			bays("PearlBrace",0,-3.8,2.46,1.22)
			for s in [-1,1]:
				bays("IceBrace" if s>0 else "ChapelBrace",s*5.6,-2.48,1.95,.92)
				lamp(s*2.24,2.26,-3.15,Color("#83baff" if s>0 else "#ff956a"),1.74,5.)
		"GlacialPeak":
			for i in range(-1,2):
				put("SpireRow",i*13.6,-1.88,4.21,1.09,.085*i).visibility_range_end=49.
			for s in [-1,1]:
				bays("OakBrace",s*8.7,20.39,2.81,.96)
				bays("IceBrace",s*9.,-4.33,2.99,1.04)
				lamp(s*5.7,2.45,21.5,Color("#ffb573"),2.6,6.31)
			bays("IceBrace",0,16.29,2.14,.93)
		"BellGrotto","Cistern":
			var cave:=key=="BellGrotto"
			var sites:Array=[[-30,1],[-12,12],[12,12],[-12,-12],[12,-12],[0,12],[0,-12]] if cave else [[0,0],[-18,0],[18,0],[0,-18],[0,18]]
			for a in sites:
				bays("IceBrace" if cave else "CopperBrace",a[0],a[1]-2.75,3.67,1.22)
				lamp(a[0]-3.29,2.5,a[1]-1.9,Color("#8bbaff" if cave else "#84ffde"),1.63,6.21)
		"room":
			bays("ChapelBrace" if tower else "IceBrace",0,-3.82,3.97,1.06 if accented else .84)
			if accented: lamp(-3.53,2.63,-2.53,Color("#ffbe6b" if tower else "#79e7ff"),1.04,5.)

