/* textgame.cpp
The oracle of game/text: the mission logic of Endless Sky, driven by the
same script as the port, with no flight and no screen. Built against the
patched official tree (tools/official.sh textgame); it prints, through the
hooks of TextLog.h, what the player reads.

    es-textgame --config DIR --resources DIR < script

The game loads the saved game that DIR/recent.txt names, and writes it
back there at each `save` and `reload`.

Each command calls what the game calls for it, in the same order (the
place in the official code is given at each one). What a panel does each
frame for missions is copied in Place::Step; the rest of the panels is
not used. Not done here, and so not in the oracle: what is not missions
(news in the spaceport, the economy of a day, fleets), which also draws
random numbers in the game.
*/

#include "Files.h"
#include "GameData.h"
#include "Logger.h"
#include "Mission.h"
#include "NPC.h"
#include "Panel.h"
#include "Personality.h"
#include "PilotProfile.h"
#include "Planet.h"
#include "PlayerInfo.h"
#include "Preferences.h"
#include "Random.h"
#include "Ship.h"
#include "ShipEvent.h"
#include "System.h"
#include "TaskQueue.h"
#include "TextLog.h"
#include "UI.h"
#include "PluginManager.h"

#include <SDL2/SDL.h>

#include <filesystem>
#include <iostream>
#include <memory>
#include <string>

using namespace std;

namespace {
	[[noreturn]] void Fail(const string &message)
	{
		TextLog::Line("==> ERROR: " + message);
		exit(1);
	}

	// A planet, or its spaceport, as PlanetPanel and SpaceportPanel see it.
	class Place : public Panel {
	public:
		explicit Place(PlayerInfo &player) : player(player) {}
		void Draw() override {}
		bool inSpaceport = false;
		bool offered = false;
		bool launch = false;

		// PlanetPanel::Step (PlanetPanel.cpp:186) and SpaceportPanel::Step
		// (SpaceportPanel.cpp:73), for missions only.
		void Step() override
		{
			// PlanetPanel.cpp:111: the flagship, as each frame asks it. It
			// fills the cache that derived conditions read
			// (`flagship planet: <name>`, PlayerInfo.cpp:4640).
			const Ship *flagship = player.Flagship();
			// PlanetPanel.cpp:112, then TakeOffIfReady (PlanetPanel.cpp:358):
			// a conversation ended in `launch`. The landing missions not yet
			// offered come first; then the take-off, done by the driver.
			if(flagship && flagship->CanBeFlagship() && player.ShouldLaunch())
			{
				if(!GetUI().IsTop(this))
					return;
				Mission *mission = player.MissionToOffer(Mission::LANDING);
				if(mission)
				{
					offered = true;
					mission->Do(Mission::OFFER, player, &GetUI());
				}
				else
					launch = true;
				return;
			}
			if(!GetUI().IsTop(this))
				return;
			Mission *mission = nullptr;
			if(inSpaceport)
			{
				mission = player.MissionToOffer(Mission::SPACEPORT);
				if(!mission)
					mission = player.MissionToOffer(Mission::LANDING);
			}
			else
				mission = player.MissionToOffer(Mission::LANDING);
			if(mission)
			{
				offered = true;
				mission->Do(Mission::OFFER, player, &GetUI());
			}
			else
				player.HandleBlockedMissions(inSpaceport ? Mission::SPACEPORT : Mission::LANDING, GetUI());
		}

	private:
		PlayerInfo &player;
	};

	void Key(UI &ui, SDL_Keycode key)
	{
		SDL_Event event = {};
		event.type = SDL_KEYDOWN;
		event.key.keysym.sym = key;
		ui.Handle(event);
	}
}



int main(int argc, char *argv[])
{
	Files::Init(argv);
	Logger::Session logSession{true};
	Preferences::Load();
	PluginManager::LoadSettings();
	unique_ptr<PlayerInfo> player = make_unique<PlayerInfo>();
	{
		TaskQueue queue;
		GameData::BeginLoad(queue, *player, true, false, true).wait();
	}
	// main.cpp:221.
	GameData::FinishLoading();
	PilotProfile::LoadProfiles();

	UI ui;
	shared_ptr<Place> place;

	// As the game loads a pilot: PlayerInfo::Load (Clear seeds the random
	// generator), then the planet panel and PlayerInfo::Land (MainPanel.cpp:104).
	auto load = [&]() {
		ui.Reset();
		place.reset();
		// The same PlayerInfo, as in the game: the conditions of the data
		// point to its store (PlayerInfo::Load clears it).
		if(!player->LoadRecent())
			Fail("no saved game in recent.txt of the config");
		if(player->GetPlanet())
		{
			place = make_shared<Place>(*player);
			ui.Push(place);
			player->Land(ui);
		}
	};
	load();

	// After each command: dialogs that only inform are closed, a
	// conversation that has ended is left, and the planet runs frames
	// until one of them offers nothing (one frame at least). An offer
	// waits for the player.
	// PlanetPanel::TakeOff (PlanetPanel.cpp:606), then Engine::Place
	// (Engine.cpp:274), which enters the system: a day passes.
	auto takeOff = [&]() {
		if(!player->TakeOff(ui, true))
			Fail("cannot take off");
		// Engine::Place (Engine.cpp:287): the NPCs that spawn or despawn.
		player->UpdateMissionNPCs();
		ui.Pop(place.get());
		place.reset();
		player->SetPlanet(nullptr);
		player->Flagship()->SetPlanet(nullptr);
		player->AdvanceDate();
		TextLog::Line("== departed");
	};

	auto settle = [&]() {
		for(int guard = 0; guard < 1000; ++guard)
		{
			ui.StepAll();
			// A panel pushed in this frame enters the stack in the next one,
			// before the player can press a key on it.
			if(!ui.IsTop(ui.Top().get()))
				ui.StepAll();
			shared_ptr<Panel> top = ui.Top();
			// The game has no RTTI: a panel is known by the pointers the hooks keep.
			if(place && top == place)
			{
				if(place->launch)
				{
					takeOff();
					return;
				}
				if(!place->offered)
					return;
				place->offered = false;
			}
			else if(top.get() == TextLog::conversation)
			{
				if(!TextLog::conversationEnded)
					return;
				Key(ui, SDLK_RETURN);
			}
			else if(top.get() == TextLog::offerDialog)
				return;
			else if(top)
				Key(ui, SDLK_RETURN);
			else
				return;
		}
		Fail("the planet offers with no end");
	};
	settle();

	auto inFlight = [&]() {
		if(player->GetPlanet())
			Fail("landed");
	};
	auto landed = [&]() {
		if(!player->GetPlanet())
			Fail("in flight");
		if(ui.Top() != place)
			Fail("a conversation or a dialog is open");
	};

	string line;
	while(getline(cin, line))
	{
		const size_t sp = line.find(' ');
		const string cmd = line.substr(0, sp);
		const string arg = (sp == string::npos ? "" : line.substr(sp + 1));
		if(cmd == "save")
		{
			player->Save();
			continue;
		}
		if(cmd == "reload")
		{
			// Saved games are only written while landed, with no panel open.
			landed();
			player->Save();
			load();
			settle();
			continue;
		}
		TextLog::Line("> " + line);
		if(cmd == "seed")
		{
			// --rngseed: every seeding gives this value (Random.cpp:54).
			Random::SetFixedSeed(stoull(arg));
			Random::Seed(0);
		}
		else if(cmd == "cond")
			TextLog::Line(arg + " = " + to_string(player->Conditions().Get(arg)));
		else if(cmd == "jump")
		{
			inFlight();
			const System *system = GameData::Systems().Find(arg);
			if(!system)
				Fail("unknown system");
			// Engine::CalculateUnpaused (Engine.cpp:1839), EnterSystem
			// (Engine.cpp:1481), then MainPanel::StepEvents (MainPanel.cpp:625, 700).
			const System *from = player->GetSystem();
			player->Flagship()->SetSystem(system);
			player->SetSystem(*system);
			player->AdvanceDate();
			TextLog::Line("== " + system->DisplayName());
			player->HandleEvent(ShipEvent(player->FlagshipPtr(), nullptr, ShipEvent::JUMP), ui);
			player->CreateEnteringMissions();
			// There is no AI: an escort that can move jumps with the player
			// (doc/flight-labels.md, F1).
			for(const Mission &mission : player->Missions())
				for(const NPC &npc : mission.NPCs())
					if(npc.ShouldSpawn() && npc.GetPersonality().IsEscort())
						for(const shared_ptr<Ship> &ship : npc.Ships())
							if(ship->GetSystem() == from && !ship->IsDestroyed() && !ship->IsDisabled())
								ship->SetSystem(system);
		}
		else if(cmd == "land")
		{
			inFlight();
			const Planet *planet = GameData::Planets().Find(arg);
			if(!planet || planet->GetSystem() != player->GetSystem())
				Fail("no such planet here");
			// Engine.cpp:594, then MainPanel.cpp:104.
			player->Flagship()->SetPlanet(planet);
			player->SetPlanet(planet);
			TextLog::Line("== landed on " + planet->DisplayName());
			place = make_shared<Place>(*player);
			ui.Push(place);
			player->Land(ui);
		}
		else if(cmd == "spaceport")
		{
			landed();
			place->inSpaceport = true;
		}
		else if(cmd == "depart")
		{
			landed();
			takeOff();
		}
		else if(cmd == "choose")
		{
			shared_ptr<Panel> top = ui.Top();
			const int n = stoi(arg);
			if(top.get() == TextLog::offerDialog)
				Key(ui, n == 1 ? 'a' : 'd');
			else if(top.get() == TextLog::conversation)
				Key(ui, '0' + n);
			else
				Fail("nothing to choose");
		}
		else if(cmd == "scan" || cmd == "board" || cmd == "assist" || cmd == "disable" || cmd == "destroy")
		{
			// What the flagship does to a ship of a mission, as AI.cpp and
			// Engine.cpp report it: a ShipEvent of the player
			// (PlayerInfo::HandleEvent), which each mission and its NPCs see.
			int type = 0;
			string name = arg;
			auto take = [&](const string &word) {
				if(name.compare(0, word.size(), word))
					return false;
				name = name.substr(word.size());
				return true;
			};
			if(cmd == "scan" && take("outfits "))
				type = ShipEvent::SCAN_OUTFITS;
			else if(cmd == "scan" && take("cargo "))
				type = ShipEvent::SCAN_CARGO;
			else if(cmd == "board")
				type = ShipEvent::BOARD;
			else if(cmd == "assist")
				type = ShipEvent::ASSIST;
			else if(cmd == "disable")
				type = ShipEvent::DISABLE;
			else if(cmd == "destroy")
				type = ShipEvent::DESTROY;
			else
				Fail("unknown command");
			shared_ptr<Ship> target;
			for(const Mission &mission : player->Missions())
				for(const NPC &npc : mission.NPCs())
					for(const shared_ptr<Ship> &ship : npc.Ships())
						if(!target && ship->GivenName() == name)
							target = ship;
			if(!target)
				Fail("no such ship");
			// The ship as the flight would leave it (doc/flight-labels.md):
			// disabled, repaired by the flagship (Ship::Board), destroyed.
			if(type == ShipEvent::DISABLE)
				target->Disable();
			else if(type == ShipEvent::ASSIST)
				target->Recharge();
			else if(type == ShipEvent::DESTROY)
				target->Destroy();
			player->HandleEvent(ShipEvent(player->FlagshipPtr(), target, type), ui);
		}
		else if(cmd == "ships")
		{
			// The ships of the missions in flight (Engine::Place): name,
			// model and system.
			for(const Mission &mission : player->Missions())
				for(const NPC &npc : mission.NPCs())
					if(npc.ShouldSpawn())
						for(const shared_ptr<Ship> &ship : npc.Ships())
							TextLog::Line("[ship] " + ship->GivenName() + " (" + ship->DisplayModelName() + ") in "
								+ (ship->GetSystem() ? ship->GetSystem()->DisplayName() : string("none")));
		}
		else if(cmd == "links")
		{
			// The links of each system in the order of the game, by pointer
			// (System::Links is a set of pointers): what a draw among them picks.
			for(const auto &it : GameData::Systems())
			{
				string out = it.first + ":";
				for(const System *link : it.second.Links())
					out += " " + link->TrueName() + ";";
				TextLog::Line(out);
			}
		}
		else if(cmd == "wait")
		{
			for(int i = stoi(arg); i > 0; --i)
				ui.StepAll();
		}
		else
			Fail("unknown command");
		settle();
	}
	return 0;
}
