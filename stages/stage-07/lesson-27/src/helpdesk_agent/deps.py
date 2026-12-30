from dataclasses import dataclass


@dataclass(frozen=True)
class HelpDeskDeps:
    desk_name: str
    knowledge: dict[str, str]


FRONT_DESK = HelpDeskDeps(
    desk_name="front-desk",
    knowledge={
        "guest": "The guest network is for visitors and does not reach internal systems.",
        "printer": "The printer is offline until facilities replaces the toner.",
    },
)

NIGHT_DESK = HelpDeskDeps(
    desk_name="night-desk",
    knowledge={
        "guest": "After hours, guest access is issued only with a staff escort.",
        "printer": "Night shift logs printer faults for the morning facilities team.",
    },
)
