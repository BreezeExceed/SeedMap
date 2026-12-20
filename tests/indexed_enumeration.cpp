#include "IndexedEnumeration.hpp"
#include <cassert>
#include <string_view>
#include <vector>
using namespace chunkbase_ui;
static_assert(indexed::withExtra(0)==1);
static_assert(indexed::withExtra(5)==6);
static_assert(indexed::withExtra(-1)==1);
static_assert(indexed::withExtra(indexed::maxCount)==indexed::maxCount);
static_assert(!indexed::isExtra(indexed::maxCount,indexed::maxCount));
static_assert(!indexed::isExtra(0,-1));
static_assert(!indexed::isExtra(0,1));

// Exercise the exact count/index routing helpers compiled into the native
// hooks, with the enumeration protocol used by launcher 1.7.8.
int main() {
    std::vector<std::string_view> originals={"zoom","drop","other_mod"};
    for (int n : {0,1,3}) {
        bool found=false;
        unsigned injected=0;
        for(int i=0;i<indexed::withExtra(n);++i) {
            std::string_view id;
            if(indexed::isExtra(n,i)) { id="chunkbase_ui"; ++injected; }
            else { assert(i<n); id=originals[i]; }
            if(id=="chunkbase_ui") found=true;
        }
        assert(found && injected==1);
        // Button has the same owner module and is eligible only when enabled.
        bool enabled=true;
        bool overlayExists=found && enabled;
        assert(overlayExists);
        enabled=false;
        overlayExists=found&&enabled;
        assert(!overlayExists);
    }
}
