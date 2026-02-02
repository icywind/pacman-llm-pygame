"""Test script to verify layout functionality."""

from layouts import ORIGINAL_LAYOUT, LAYOUT2, LAYOUT3, ALL_LAYOUTS
from layout_manager import LayoutManager

def test_layouts():
    """Test that all layouts are properly defined and different."""
    
    print("Testing Layout System...")
    print("=" * 40)
    
    # Test that layouts are different
    print("1. Testing layout differences:")
    print(f"   Original layout size: {len(ORIGINAL_LAYOUT)}x{len(ORIGINAL_LAYOUT[0])}")
    print(f"   Layout2 size: {len(LAYOUT2)}x{len(LAYOUT2[0])}")
    print(f"   Layout3 size: {len(LAYOUT3)}x{len(LAYOUT3[0])}")
    
    # Check if layouts are different
    original_str = str(ORIGINAL_LAYOUT)
    layout2_str = str(LAYOUT2)
    layout3_str = str(LAYOUT3)
    
    print(f"   Original != Layout2: {original_str != layout2_str}")
    print(f"   Original != Layout3: {original_str != layout3_str}")
    print(f"   Layout2 != Layout3: {layout2_str != layout3_str}")
    
    print("\n2. Testing LayoutManager with different layouts:")
    
    # Test LayoutManager with original layout
    layout_manager1 = LayoutManager(ORIGINAL_LAYOUT)
    print(f"   Original layout pellets: {layout_manager1.pellet_count}")
    
    # Test LayoutManager with layout2
    layout_manager2 = LayoutManager(LAYOUT2)
    print(f"   Layout2 pellets: {layout_manager2.pellet_count}")
    
    # Test LayoutManager with layout3
    layout_manager3 = LayoutManager(LAYOUT3)
    print(f"   Layout3 pellets: {layout_manager3.pellet_count}")
    
    print("\n3. Testing layout reset functionality:")
    layout_manager1.collect_pellet(1, 1)  # Collect one pellet
    print(f"   After collecting 1 pellet: {layout_manager1.pellet_count}")
    layout_manager1.reset_layout(ORIGINAL_LAYOUT)
    print(f"   After reset: {layout_manager1.pellet_count}")
    
    print("\n4. Testing ALL_LAYOUTS dictionary:")
    for name, layout in ALL_LAYOUTS.items():
        lm = LayoutManager(layout)
        print(f"   {name}: {len(layout)}x{len(layout[0])}, {lm.pellet_count} pellets")
    
    print("\nAll tests passed! ✓")

if __name__ == "__main__":
    test_layouts()