#include <sstream>
#include <string>
#include <iostream>
#include <cstdint>
using namespace std;
    string threeDP(double d)
    {
        ostringstream toReturn;

        d *= 1000;

        std::int64_t asInt = static_cast<std::int64_t>(d);

        d -= asInt;
        if (d >= 0.5)
        {
            asInt += 1;
        }

        int fractionalPart = asInt % 1000;

        toReturn << asInt / 1000 << ".";

        if (fractionalPart < 100)
        {
            toReturn << "0";
        }
        if (fractionalPart < 10)
        {
            toReturn << "0";
        }

        toReturn << asInt % 1000;

        return toReturn.str();
    }


int main(int argc, char** argv) { for(int i=1;i<argc;++i) cout << threeDP(stod(argv[i])) << "\n"; }
