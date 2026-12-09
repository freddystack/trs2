from enum import Enum


class InteractionTypes(Enum):
    LIKE = "like"
    UNASSIGNED = "unassigned"
    BLOCKED = "blocked"
    DISLIKED = "disliked"
    
class TransportTypes(Enum):
    PLANE = "plane"
    TRAIN = "train"
    BUS = "bus"
    CAR = "car"
    SHIP = "ship"
    BIKE = "bike"
    TAXI = "taxi"
    WALK = "walk"
    RUN = "run"
    UNASSIGNED = "unassigned"
    
class FileTypes(Enum):
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    UNASSIGNED = "unassigned"
    
class States(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    BLOCKED = "blocked"