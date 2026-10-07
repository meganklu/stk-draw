# TODO: change type to a different data type than string?
# Determine number of connections possible for a given type, restrict type for given stk TopologyGraph subclass, etc.
# TODO: check if the color is valid? or check that color values are [0, 255] elsewhere

from collections import abc
from dataclasses import dataclass, field
from itertools import count

@dataclass
class Vertex:
    """
    Represents a vertex in a topology graph.
    """

    _id: int
    _position: abc.Sequence[tuple[float, float, float]]
    _type: str
    _color: abc.Sequence[tuple[int, int, int]]

    @property
    def id(self) -> int:
        """
        Get the id.

        Returns:
            The id of the :class:`Vertex`.
        """
        return self._id
    
    @property
    def position(self) -> abc.Sequence[tuple[float, float, float]]:
        """
        Get the position.

        Returns:
            The position of the :class:`Vertex`.
        """
        return self._position

    @property
    def type(self) -> str:
        """
        Get the type (stk Vertex subclass).
        
        Returns:
            The stk Vertex subclass of the :class:`Vertex`.
        """
        return self._type

    @property
    def color(self) -> abc.Sequence[tuple[int, int, int]]:
        """
        Get the color.
        
        Returns:
            The color of the :class:`Vertex`.
        """
        return self._color

    @position.setter
    def position(self, position: abc.Sequence[tuple[float, float, float]]):
        """
        Modify the vertex to a certain position.
        """
        self._position = position

    @type.setter
    def type(self, type: str):
        """
        Modify the vertex to a certain position.
        """
        self._type = type

    @color.setter
    def color(self, color: abc.Sequence[tuple[int, int, int]]):
        """
        Modify the vertex to a certain color.
        """
        self._color = color

    def to_dict(self) -> dict:
        """
        Get a dictionary version of the vertex information.
        """
        return {
            "id": int(self._id),
            "position": [float(p) for p in self._position],
            "type": self._type,
            "color": [int(c) for c in self._color],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Vertex":
        """
        Create an :class:`.Vertex` object from a dictionary.
        """
        return cls(data["id"], data["position"], data["type"], data["color"])