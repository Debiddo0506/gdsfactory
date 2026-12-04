import json

import jsonschema
import yaml

from gdsfactory.config import PATH


def test_schematic() -> None:
    schema_path_json = PATH.schema_netlist
    schema_dict = json.loads(schema_path_json.read_text())

    yaml_text = """

name: pads

instances:
    bl:
      component: pad
    tl:
      component: pad
    br:
      component: pad
    tr:
      component: pad

placements:
    tl:
        x: -200
        y: 500

    br:
        x: 400
        y: 400

    tr:
        x: 400
        y: 600


routes:
    electrical:
        settings:
            separation: 20
            width: 10
            path_length_match_loops: 2
            end_straight_length: 100
        links:
            tl,e3: tr,e1
            bl,e3: br,e1
    optical:
        settings:
            radius: 100
        links:
            bl,e4: br,e3
"""

    yaml_dict = yaml.safe_load(yaml_text)
    jsonschema.validate(yaml_dict, schema_dict)

    # from gdsfactory.components import factory
    # c = Netlist(factory=factory)
    # c.add_instance("mmi1", "mmi1x2", length=13.3)


def test_schematic_custom_port_offsets() -> None:
    import gdsfactory as gf
    from gdsfactory.components._schematic import schematic

    ports = [
        {"name": "o1", "side": "left", "type": "photonic"},
        {"name": "o2", "side": "left", "type": "photonic"},
        {"name": "o3", "side": "right", "type": "photonic"},
        {"name": "top_pad", "side": "top", "type": "electric"},
    ]

    default_fn = schematic("modulator", ["modulator"], ports)
    default_s = default_fn()
    assert default_s.ports["o1"].x == -1.0
    assert default_s.ports["o1"].y == -0.25
    assert default_s.ports["o2"].y == 0.25
    assert default_s.ports["o3"].x == 1.0
    assert default_s.ports["top_pad"].y == 1.0

    @gf.cell(
        schematic_function=schematic(
            "modulator", ["modulator"], ports, x_side=2.5, y_side=1.5, spacing=1.0
        )
    )
    def custom_mod(length: float = 10.0) -> gf.Component:
        return gf.components.straight(length=length)

    custom_s = gf.kcl.factories["custom_mod"].get_schematic(length=10.0)
    assert custom_s.ports["o1"].x == -2.5
    assert custom_s.ports["o1"].y == -0.5
    assert custom_s.ports["o2"].y == 0.5
    assert custom_s.ports["o3"].x == 2.5
    assert custom_s.ports["top_pad"].y == 1.5
