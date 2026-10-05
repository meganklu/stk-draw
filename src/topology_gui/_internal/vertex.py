# TODO: change type to a different data type than string?
# Determine number of connections possible for a given type, restrict type for given stk TopologyGraph subclass, etc.
# TODO: check if the color is valid? or check that color values are [0, 255] elsewhere

import typing

import numpy as np

class Vertex:
    """
    Represents a vertex in a topology graph.
    """

    def __init__(
            self,
            id: int,
            position: tuple[float, float, float] | np.ndarray,
            type: str,
            color: (tuple[int, int, int] | np.ndarray) = np.array([255, 255, 255], dtype=np.uint8)
    ) -> None:
        """
        Initialize a :class:`.Vertex`.

        Parameters:
            id:
                The id of the vertex.

            position:
                The position of the vertex.
            
            type:
                The stk Vertex subclass of the vertex.
            
            color:
                The RGB values for the color of the vertex.
        """
        self._id = id
        self._position = np.array(position, dtype=np.float64)
        self._type = type
        self._color = np.array(color, dtype=np.uint8)

    def clone(self) -> typing.Self:
        """
        Return a clone.

        Returns:
            The clone.
        """
        clone = self.__class__.__new__(self.__class__)
        Vertex.__init__(clone, self._id, self._position. self._type, self._color)
        return clone

    def get_id(self) -> int:
        """
        Get the id.

        Returns:
            The id of the :class:`Vertex`.
        """
        return self._id

    def get_position(self) -> np.ndarray:
        """
        Get the position.

        Returns:
            The position of the :class:`Vertex`.
        """
        return np.array(self._position)

    def get_type(self) -> str:
        """
        Get the type (stk Vertex subclass).
        
        Returns:
            The stk Vertex subclass of the :class:`Vertex`.
        """
        return self._type

    def get_color(self) -> np.ndarray:
        """
        Get the color.
        
        Returns:
            The color of the :class:`Vertex`.
        """
        return np.array(self._color)

    def _with_position(
            self, 
            position: tuple[float, float, float] | np.ndarray
    ) -> typing.Self:
        """
        Modify the vertex to a certain position.
        """
        self._position = np.array(position, dtype=np.float64)
        return self

    def with_position(
            self, 
            position: tuple[float, float, float] | np.ndarray
    ) -> typing.Self:
        """
        Get a clone at a certain position.

        Parameters:
            position:
                The desired position of the clone.

        Returns:
            The clone.
        """
        return self.clone()._with_position(position)

    def _with_type(self, type: str) -> typing.Self:
        """
        Modify the vertex to a certain position.
        """
        self._type = type
        return self

    def with_type(self, type: str) -> typing.Self:
        """
        Get a clone with a certain type.

        Parameters:
            type:
                The desired type of the clone.

        Returns:
            The clone.
        """
        return self.clone()._with_type(type)

    def _with_color(
            self, 
            color: tuple[int, int, int] | np.ndarray
    ) -> typing.Self:
        """
        Modify the vertex to a certain color.
        """
        self._color = np.array(color, dtype=np.uint8)
        return self

    def with_color(
            self, 
            color: tuple[int, int, int] | np.ndarray
    ) -> typing.Self:
        """
        Get a clone with a certain color.

        Parameters:
            color:
                The desired color of the clone.

        Returns:
            The clone.
        """
        return self.clone()._with_color(color)

    def __str__(self) -> str:
        position = self._position.tolist()
        color = self._color.tolist()
        return f"Vertex(id={self._id}, position={position}, type={self._type}, color={color})"

    def __repr__(self) -> str:
        return str(self)