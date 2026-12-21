#!/usr/bin/env python3
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MODULE = REPO / "src" / "quickshell" / "singletons" / "audio" / "LyricsParse.js"
REAL_NODE = shutil.which("node")

LRCLIB_YAML = "version: '1.0'\nmetadata:\n  title: Yesterday\n  artist: The Beatles\n  album: Help!\n  duration_ms: 126000\n  instrumental: false\n  language: en\nlines:\n- text: Yesterday, all my troubles seemed so far away\n  start_ms: 4620\n  end_ms: 11266\n  words:\n  - text: 'Yesterday, '\n    start_ms: 4620\n  - text: 'all '\n    start_ms: 7895\n  - text: 'my '\n    start_ms: 8291\n  - text: 'troubles '\n    start_ms: 8478\n  - text: 'seemed '\n    start_ms: 9060\n  - text: 'so '\n    start_ms: 9735\n  - text: 'far '\n    start_ms: 10146\n  - text: away\n    start_ms: 10652\n- text: Now it looks as though they're here to stay\n  start_ms: 13470\n  end_ms: 16466\n  words:\n  - text: 'Now '\n    start_ms: 13470\n  - text: 'it '\n    start_ms: 13717\n  - text: 'looks '\n    start_ms: 13932\n  - text: 'as '\n    start_ms: 14350\n  - text: 'though '\n    start_ms: 14558\n  - text: 'they''re '\n    start_ms: 15087\n  - text: 'here '\n    start_ms: 15635\n  - text: 'to '\n    start_ms: 16060\n  - text: stay\n    start_ms: 16267\n- text: Oh, I believe in yesterday\n  start_ms: 17160\n  end_ms: 20986\n  words:\n  - text: 'Oh, '\n    start_ms: 17160\n  - text: 'I '\n    start_ms: 17504\n  - text: 'believe '\n    start_ms: 17646\n  - text: 'in '\n    start_ms: 19064\n  - text: yesterday\n    start_ms: 19499\n- text: Suddenly, I'm not half the man I used to be\n  start_ms: 22640\n  end_ms: 28539\n  words:\n  - text: 'Suddenly, '\n    start_ms: 22640\n  - text: 'I''m '\n    start_ms: 25438\n  - text: 'not '\n    start_ms: 25832\n  - text: 'half '\n    start_ms: 26140\n  - text: 'the '\n    start_ms: 26628\n  - text: 'man '\n    start_ms: 27018\n  - text: 'I '\n    start_ms: 27448\n  - text: 'used '\n    start_ms: 27640\n  - text: 'to '\n    start_ms: 28095\n  - text: be\n    start_ms: 28309\n- text: There's a shadow hanging over me\n  start_ms: 30360\n  end_ms: 33135\n  words:\n  - text: 'There''s '\n    start_ms: 30360\n  - text: 'a '\n    start_ms: 31158\n  - text: 'shadow '\n    start_ms: 31311\n  - text: 'hanging '\n    start_ms: 31914\n  - text: 'over '\n    start_ms: 32459\n  - text: me\n    start_ms: 33003\n- text: Oh, yesterday came suddenly\n  start_ms: 34220\n  end_ms: 37801\n  words:\n  - text: 'Oh, '\n    start_ms: 34220\n  - text: 'yesterday '\n    start_ms: 34676\n  - text: 'came '\n    start_ms: 36047\n  - text: suddenly\n    start_ms: 36837\n- text: Why she had to go\n  start_ms: 39860\n  end_ms: 43463\n  words:\n  - text: 'Why '\n    start_ms: 39860\n  - text: 'she '\n    start_ms: 40742\n  - text: 'had '\n    start_ms: 41974\n  - text: 'to '\n    start_ms: 42666\n  - text: go\n    start_ms: 43301\n- text: I don't know, she wouldn't say\n  start_ms: 44180\n  end_ms: 47295\n  words:\n  - text: 'I '\n    start_ms: 44180\n  - text: 'don''t '\n    start_ms: 44367\n  - text: 'know, '\n    start_ms: 44872\n  - text: 'she '\n    start_ms: 45603\n  - text: 'wouldn''t '\n    start_ms: 45928\n  - text: say\n    start_ms: 46694\n- text: I said something wrong\n  start_ms: 49360\n  end_ms: 53260\n  words:\n  - text: 'I '\n    start_ms: 49360\n  - text: 'said '\n    start_ms: 50135\n  - text: 'something '\n    start_ms: 51511\n  - text: wrong\n    start_ms: 52920\n- text: Now I long for yesterday\n  start_ms: 54050\n  end_ms: 57231\n  words:\n  - text: 'Now '\n    start_ms: 54050\n  - text: 'I '\n    start_ms: 54341\n  - text: 'long '\n    start_ms: 54524\n  - text: 'for '\n    start_ms: 55261\n  - text: yesterday\n    start_ms: 55711\n- text: Yesterday, love was such an easy game to play\n  start_ms: 59530\n  end_ms: 66012\n  words:\n  - text: 'Yesterday, '\n    start_ms: 59530\n  - text: 'love '\n    start_ms: 62555\n  - text: 'was '\n    start_ms: 63063\n  - text: 'such '\n    start_ms: 63346\n  - text: 'an '\n    start_ms: 63763\n  - text: 'easy '\n    start_ms: 64024\n  - text: 'game '\n    start_ms: 64497\n  - text: 'to '\n    start_ms: 64853\n  - text: play\n    start_ms: 65203\n- text: Now I need a place to hide away\n  start_ms: 67840\n  end_ms: 71100\n  words:\n  - text: 'Now '\n    start_ms: 67840\n  - text: 'I '\n    start_ms: 68330\n  - text: 'need '\n    start_ms: 68528\n  - text: 'a '\n    start_ms: 69073\n  - text: 'place '\n    start_ms: 69301\n  - text: 'to '\n    start_ms: 69849\n  - text: 'hide '\n    start_ms: 70112\n  - text: away\n    start_ms: 70728\n- text: Oh, I believe in yesterday\n  start_ms: 71800\n  end_ms: 75514\n  words:\n  - text: 'Oh, '\n    start_ms: 71800\n  - text: 'I '\n    start_ms: 72208\n  - text: 'believe '\n    start_ms: 72395\n  - text: 'in '\n    start_ms: 73757\n  - text: yesterday\n    start_ms: 74310\n- text: Why she had to go\n  start_ms: 77380\n  end_ms: 80966\n  words:\n  - text: 'Why '\n    start_ms: 77380\n  - text: 'she '\n    start_ms: 78185\n  - text: 'had '\n    start_ms: 79385\n  - text: 'to '\n    start_ms: 80201\n  - text: go\n    start_ms: 80811\n- text: I don't know, she wouldn't say\n  start_ms: 81640\n  end_ms: 85011\n  words:\n  - text: 'I '\n    start_ms: 81640\n  - text: 'don''t '\n    start_ms: 81753\n  - text: 'know, '\n    start_ms: 82262\n  - text: 'she '\n    start_ms: 83198\n  - text: 'wouldn''t '\n    start_ms: 83549\n  - text: say\n    start_ms: 84516\n- text: I said something wrong\n  start_ms: 86990\n  end_ms: 90920\n  words:\n  - text: 'I '\n    start_ms: 86990\n  - text: 'said '\n    start_ms: 87810\n  - text: 'something '\n    start_ms: 89219\n  - text: wrong\n    start_ms: 90478\n- text: Now I long for yesterday\n  start_ms: 91530\n  end_ms: 94911\n  words:\n  - text: 'Now '\n    start_ms: 91530\n  - text: 'I '\n    start_ms: 91915\n  - text: 'long '\n    start_ms: 92133\n  - text: 'for '\n    start_ms: 92906\n  - text: yesterday\n    start_ms: 93372\n- text: Yesterday, love was such an easy game to play\n  start_ms: 97280\n  end_ms: 103988\n  words:\n  - text: 'Yesterday, '\n    start_ms: 97280\n  - text: 'love '\n    start_ms: 100504\n  - text: 'was '\n    start_ms: 101055\n  - text: 'such '\n    start_ms: 101406\n  - text: 'an '\n    start_ms: 101980\n  - text: 'easy '\n    start_ms: 102184\n  - text: 'game '\n    start_ms: 102486\n  - text: 'to '\n    start_ms: 102976\n  - text: play\n    start_ms: 103372\n- text: Now I need a place to hide away\n  start_ms: 105310\n  end_ms: 108365\n  words:\n  - text: 'Now '\n    start_ms: 105310\n  - text: 'I '\n    start_ms: 105812\n  - text: 'need '\n    start_ms: 106003\n  - text: 'a '\n    start_ms: 106445\n  - text: 'place '\n    start_ms: 106673\n  - text: 'to '\n    start_ms: 107206\n  - text: 'hide '\n    start_ms: 107434\n  - text: away\n    start_ms: 107986\n- text: Oh, I believe in yesterday\n  start_ms: 109260\n  end_ms: 113244\n  words:\n  - text: 'Oh, '\n    start_ms: 109260\n  - text: 'I '\n    start_ms: 109775\n  - text: 'believe '\n    start_ms: 109968\n  - text: 'in '\n    start_ms: 111439\n  - text: yesterday\n    start_ms: 111880\nplain: |-\n  Yesterday, all my troubles seemed so far away\n  Now it looks as though they're here to stay\n  Oh, I believe in yesterday\n\n  Suddenly, I'm not half the man I used to be\n  There's a shadow hanging over me\n  Oh, yesterday came suddenly\n\n  Why she had to go\n  I don't know, she wouldn't say\n  I said something wrong\n  Now I long for yesterday\n\n  Yesterday, love was such an easy game to play\n  Now I need a place to hide away\n  Oh, I believe in yesterday\n\n  Why she had to go\n  I don't know, she wouldn't say\n  I said something wrong\n  Now I long for yesterday\n\n  Yesterday, love was such an easy game to play\n  Now I need a place to hide away\n  Oh, I believe in yesterday\n"
LRCRED_YAML = 'version: \'1.0\'\n\nmetadata:\n  title: "Yesterday (2009 - Remaster)"\n  artist: "The Beatles"\n  album: "Help!"\n  duration_ms: 125736\n  language: "en"\n\nlines:\n  - text: "Yesterday"\n    start_ms: 5423\n    end_ms: 7334\n    words:\n      - text: "Yes"\n        start_ms: 5423\n        end_ms: 5733\n      - text: "ter"\n        start_ms: 5733\n        end_ms: 5896\n      - text: "day"\n        start_ms: 5896\n        end_ms: 7334\n  - text: "All my troubles seemed so far away"\n    start_ms: 8515\n    end_ms: 12938\n    words:\n      - text: "All "\n        start_ms: 8515\n        end_ms: 8855\n      - text: "my "\n        start_ms: 8855\n        end_ms: 9195\n      - text: "trou"\n        start_ms: 9195\n        end_ms: 9236\n      - text: "bles "\n        start_ms: 9236\n        end_ms: 9795\n      - text: "seemed "\n        start_ms: 9795\n        end_ms: 10151\n      - text: "so "\n        start_ms: 10151\n        end_ms: 10535\n      - text: "far "\n        start_ms: 10535\n        end_ms: 11297\n      - text: "a"\n        start_ms: 11297\n        end_ms: 11375\n      - text: "way"\n        start_ms: 11375\n        end_ms: 12938\n  - text: "Now it looks as though they\'re here to stay"\n    start_ms: 13441\n    end_ms: 17117\n    words:\n      - text: "Now "\n        start_ms: 13441\n        end_ms: 13715\n      - text: "it "\n        start_ms: 13715\n        end_ms: 14001\n      - text: "looks "\n        start_ms: 14001\n        end_ms: 14316\n      - text: "as "\n        start_ms: 14316\n        end_ms: 14515\n      - text: "though "\n        start_ms: 14515\n        end_ms: 14994\n      - text: "they\'re "\n        start_ms: 14994\n        end_ms: 15396\n      - text: "here "\n        start_ms: 15396\n        end_ms: 15915\n      - text: "to "\n        start_ms: 15915\n        end_ms: 16136\n      - text: "stay"\n        start_ms: 16136\n        end_ms: 17117\n  - text: "Oh, I believe in yesterday"\n    start_ms: 17319\n    end_ms: 22454\n    words:\n      - text: "Oh, "\n        start_ms: 17319\n        end_ms: 17824\n      - text: "I "\n        start_ms: 17824\n        end_ms: 18353\n      - text: "be"\n        start_ms: 18353\n        end_ms: 18725\n      - text: "lieve "\n        start_ms: 18725\n        end_ms: 19875\n      - text: "in "\n        start_ms: 19875\n        end_ms: 20204\n      - text: "yes"\n        start_ms: 20204\n        end_ms: 20796\n      - text: "ter"\n        start_ms: 20796\n        end_ms: 21155\n      - text: "day"\n        start_ms: 21155\n        end_ms: 22454\n  - text: "Suddenly"\n    start_ms: 22636\n    end_ms: 24604\n    words:\n      - text: "Sud"\n        start_ms: 22636\n        end_ms: 22695\n      - text: "den"\n        start_ms: 22695\n        end_ms: 23136\n      - text: "ly"\n        start_ms: 23136\n        end_ms: 24604\n  - text: "I\'m not half the man I used to be"\n    start_ms: 25756\n    end_ms: 29605\n    words:\n      - text: "I\'m "\n        start_ms: 25756\n        end_ms: 26073\n      - text: "not "\n        start_ms: 26073\n        end_ms: 26412\n      - text: "half "\n        start_ms: 26412\n        end_ms: 26715\n      - text: "the "\n        start_ms: 26715\n        end_ms: 26946\n      - text: "man "\n        start_ms: 26946\n        end_ms: 27345\n      - text: "I "\n        start_ms: 27345\n        end_ms: 27664\n      - text: "used "\n        start_ms: 27664\n        end_ms: 28035\n      - text: "to "\n        start_ms: 28035\n        end_ms: 28267\n      - text: "be"\n        start_ms: 28267\n        end_ms: 29605\n  - text: "There\'s a shadow hanging over me"\n    start_ms: 30655\n    end_ms: 34386\n    words:\n      - text: "There\'s "\n        start_ms: 30655\n        end_ms: 30935\n      - text: "a "\n        start_ms: 30935\n        end_ms: 31136\n      - text: "sha"\n        start_ms: 31136\n        end_ms: 31155\n      - text: "dow "\n        start_ms: 31155\n        end_ms: 31872\n      - text: "han"\n        start_ms: 31872\n        end_ms: 31916\n      - text: "ging "\n        start_ms: 31916\n        end_ms: 32399\n      - text: "o"\n        start_ms: 32399\n        end_ms: 33075\n      - text: "ver "\n        start_ms: 33075\n        end_ms: 33395\n      - text: "me"\n        start_ms: 33395\n        end_ms: 34386\n  - text: "Oh, yesterday came suddenly"\n    start_ms: 34656\n    end_ms: 39663\n    words:\n      - text: "Oh, "\n        start_ms: 34656\n        end_ms: 35093\n      - text: "yes"\n        start_ms: 35093\n        end_ms: 35495\n      - text: "ter"\n        start_ms: 35495\n        end_ms: 35855\n      - text: "day "\n        start_ms: 35855\n        end_ms: 37037\n      - text: "came "\n        start_ms: 37037\n        end_ms: 37416\n      - text: "sud"\n        start_ms: 37416\n        end_ms: 38016\n      - text: "den"\n        start_ms: 38016\n        end_ms: 38435\n      - text: "ly"\n        start_ms: 38435\n        end_ms: 39663\n  - text: "Why she had to go"\n    start_ms: 39916\n    end_ms: 43672\n    words:\n      - text: "Why "\n        start_ms: 39916\n        end_ms: 41136\n      - text: "she "\n        start_ms: 41136\n        end_ms: 42416\n      - text: "had "\n        start_ms: 42416\n        end_ms: 43035\n      - text: "to "\n        start_ms: 43035\n        end_ms: 43652\n      - text: "go"\n        start_ms: 43652\n        end_ms: 43672\n  - text: "I don\'t know, she wouldn\'t say"\n    start_ms: 44276\n    end_ms: 47040\n    words:\n      - text: "I "\n        start_ms: 44276\n        end_ms: 44605\n      - text: "don\'t "\n        start_ms: 44605\n        end_ms: 45198\n      - text: "know, "\n        start_ms: 45198\n        end_ms: 45755\n      - text: "she "\n        start_ms: 45755\n        end_ms: 46196\n      - text: "would"\n        start_ms: 46196\n        end_ms: 46715\n      - text: "n\'t "\n        start_ms: 46715\n        end_ms: 47020\n      - text: "say"\n        start_ms: 47020\n        end_ms: 47040\n  - text: "I said something wrong"\n    start_ms: 49836\n    end_ms: 53556\n    words:\n      - text: "I "\n        start_ms: 49836\n        end_ms: 51016\n      - text: "said "\n        start_ms: 51016\n        end_ms: 52255\n      - text: "some"\n        start_ms: 52255\n        end_ms: 52895\n      - text: "thing "\n        start_ms: 52895\n        end_ms: 53516\n      - text: "wrong"\n        start_ms: 53516\n        end_ms: 53556\n  - text: "Now I long for yesterday"\n    start_ms: 54123\n    end_ms: 57256\n    words:\n      - text: "Now "\n        start_ms: 54123\n        end_ms: 54484\n      - text: "I "\n        start_ms: 54484\n        end_ms: 54916\n      - text: "long "\n        start_ms: 54916\n        end_ms: 55675\n      - text: "for "\n        start_ms: 55675\n        end_ms: 56000\n      - text: "yes"\n        start_ms: 56000\n        end_ms: 56636\n      - text: "ter"\n        start_ms: 56636\n        end_ms: 57236\n      - text: "day"\n        start_ms: 57236\n        end_ms: 57256\n  - text: "Yesterday"\n    start_ms: 59711\n    end_ms: 61656\n    words:\n      - text: "Yes"\n        start_ms: 59711\n        end_ms: 59976\n      - text: "ter"\n        start_ms: 59976\n        end_ms: 59995\n      - text: "day"\n        start_ms: 59995\n        end_ms: 61656\n  - text: "Love was such an easy game to play"\n    start_ms: 62816\n    end_ms: 65855\n    words:\n      - text: "Love "\n        start_ms: 62816\n        end_ms: 63175\n      - text: "was "\n        start_ms: 63175\n        end_ms: 63485\n      - text: "such "\n        start_ms: 63485\n        end_ms: 63790\n      - text: "an "\n        start_ms: 63790\n        end_ms: 63999\n      - text: "ea"\n        start_ms: 63999\n        end_ms: 64395\n      - text: "sy "\n        start_ms: 64395\n        end_ms: 64816\n      - text: "game "\n        start_ms: 64816\n        end_ms: 65555\n      - text: "to "\n        start_ms: 65555\n        end_ms: 65830\n      - text: "play"\n        start_ms: 65830\n        end_ms: 65855\n  - text: "Now I need a place to hide away"\n    start_ms: 67955\n    end_ms: 71660\n    words:\n      - text: "Now "\n        start_ms: 67955\n        end_ms: 68191\n      - text: "I "\n        start_ms: 68191\n        end_ms: 68481\n      - text: "need "\n        start_ms: 68481\n        end_ms: 68915\n      - text: "a "\n        start_ms: 68915\n        end_ms: 69155\n      - text: "place "\n        start_ms: 69155\n        end_ms: 69555\n      - text: "to "\n        start_ms: 69555\n        end_ms: 69914\n      - text: "hide "\n        start_ms: 69914\n        end_ms: 70545\n      - text: "a"\n        start_ms: 70545\n        end_ms: 70850\n      - text: "way"\n        start_ms: 70850\n        end_ms: 71660\n  - text: "Oh, I believe in yesterday"\n    start_ms: 71761\n    end_ms: 77083\n    words:\n      - text: "Oh, "\n        start_ms: 71761\n        end_ms: 72335\n      - text: "I "\n        start_ms: 72335\n        end_ms: 73035\n      - text: "be"\n        start_ms: 73035\n        end_ms: 73446\n      - text: "lieve "\n        start_ms: 73446\n        end_ms: 74585\n      - text: "in "\n        start_ms: 74585\n        end_ms: 74933\n      - text: "yes"\n        start_ms: 74933\n        end_ms: 75515\n      - text: "ter"\n        start_ms: 75515\n        end_ms: 75875\n      - text: "day"\n        start_ms: 75875\n        end_ms: 77083\n  - text: "Why she had to go"\n    start_ms: 77415\n    end_ms: 81226\n    words:\n      - text: "Why "\n        start_ms: 77415\n        end_ms: 78695\n      - text: "she "\n        start_ms: 78695\n        end_ms: 79956\n      - text: "had "\n        start_ms: 79956\n        end_ms: 80575\n      - text: "to "\n        start_ms: 80575\n        end_ms: 81206\n      - text: "go"\n        start_ms: 81206\n        end_ms: 81226\n  - text: "I don\'t know, she wouldn\'t say"\n    start_ms: 81718\n    end_ms: 84695\n    words:\n      - text: "I "\n        start_ms: 81718\n        end_ms: 82144\n      - text: "don\'t "\n        start_ms: 82144\n        end_ms: 82647\n      - text: "know, "\n        start_ms: 82647\n        end_ms: 83456\n      - text: "she "\n        start_ms: 83456\n        end_ms: 83975\n      - text: "would"\n        start_ms: 83975\n        end_ms: 84368\n      - text: "n\'t "\n        start_ms: 84368\n        end_ms: 84675\n      - text: "say"\n        start_ms: 84675\n        end_ms: 84695\n  - text: "I said something wrong"\n    start_ms: 87375\n    end_ms: 91075\n    words:\n      - text: "I "\n        start_ms: 87375\n        end_ms: 88535\n      - text: "said "\n        start_ms: 88535\n        end_ms: 89795\n      - text: "some"\n        start_ms: 89795\n        end_ms: 90428\n      - text: "thing "\n        start_ms: 90428\n        end_ms: 91035\n      - text: "wrong"\n        start_ms: 91035\n        end_ms: 91075\n  - text: "Now I long for yesterday"\n    start_ms: 91655\n    end_ms: 94795\n    words:\n      - text: "Now "\n        start_ms: 91655\n        end_ms: 92015\n      - text: "I "\n        start_ms: 92015\n        end_ms: 92377\n      - text: "long "\n        start_ms: 92377\n        end_ms: 93195\n      - text: "for "\n        start_ms: 93195\n        end_ms: 93555\n      - text: "yes"\n        start_ms: 93555\n        end_ms: 94135\n      - text: "ter"\n        start_ms: 94135\n        end_ms: 94775\n      - text: "day"\n        start_ms: 94775\n        end_ms: 94795\n  - text: "Yesterday"\n    start_ms: 97370\n    end_ms: 99290\n    words:\n      - text: "Yes"\n        start_ms: 97370\n        end_ms: 97655\n      - text: "ter"\n        start_ms: 97655\n        end_ms: 97855\n      - text: "day"\n        start_ms: 97855\n        end_ms: 99290\n  - text: "Love was such an easy game to play"\n    start_ms: 100495\n    end_ms: 103475\n    words:\n      - text: "Love "\n        start_ms: 100495\n        end_ms: 100855\n      - text: "was "\n        start_ms: 100855\n        end_ms: 101149\n      - text: "such "\n        start_ms: 101149\n        end_ms: 101456\n      - text: "an "\n        start_ms: 101456\n        end_ms: 101681\n      - text: "ea"\n        start_ms: 101681\n        end_ms: 102075\n      - text: "sy "\n        start_ms: 102075\n        end_ms: 102475\n      - text: "game "\n        start_ms: 102475\n        end_ms: 103175\n      - text: "to "\n        start_ms: 103175\n        end_ms: 103453\n      - text: "play"\n        start_ms: 103453\n        end_ms: 103475\n  - text: "Now I need a place to hide away"\n    start_ms: 105535\n    end_ms: 109133\n    words:\n      - text: "Now "\n        start_ms: 105535\n        end_ms: 105775\n      - text: "I "\n        start_ms: 105775\n        end_ms: 106060\n      - text: "need "\n        start_ms: 106060\n        end_ms: 106435\n      - text: "a "\n        start_ms: 106435\n        end_ms: 106655\n      - text: "place "\n        start_ms: 106655\n        end_ms: 107115\n      - text: "to "\n        start_ms: 107115\n        end_ms: 107435\n      - text: "hide "\n        start_ms: 107435\n        end_ms: 108115\n      - text: "a"\n        start_ms: 108115\n        end_ms: 108415\n      - text: "way"\n        start_ms: 108415\n        end_ms: 109133\n  - text: "Oh, I believe in yesterday"\n    start_ms: 109520\n    end_ms: 114683\n    words:\n      - text: "Oh, "\n        start_ms: 109520\n        end_ms: 109996\n      - text: "I "\n        start_ms: 109996\n        end_ms: 110596\n      - text: "be"\n        start_ms: 110596\n        end_ms: 110975\n      - text: "lieve "\n        start_ms: 110975\n        end_ms: 112108\n      - text: "in "\n        start_ms: 112108\n        end_ms: 112461\n      - text: "yes"\n        start_ms: 112461\n        end_ms: 113055\n      - text: "ter"\n        start_ms: 113055\n        end_ms: 113415\n      - text: "day"\n        start_ms: 113415\n        end_ms: 114683\n  - text: "Mmm, mmm, mmm, mmm, mmm, mmm-mmm"\n    start_ms: 114977\n    end_ms: 120768\n    words:\n      - text: "Mmm, "\n        start_ms: 114977\n        end_ms: 115675\n      - text: "mmm, "\n        start_ms: 115675\n        end_ms: 116435\n      - text: "mmm, "\n        start_ms: 116435\n        end_ms: 117166\n      - text: "mmm, "\n        start_ms: 117166\n        end_ms: 117895\n      - text: "mmm, "\n        start_ms: 117895\n        end_ms: 118730\n      - text: "mmm-"\n        start_ms: 118730\n        end_ms: 118740\n      - text: "mmm"\n        start_ms: 118735\n        end_ms: 120768\n\nplain: |\n  Yesterday\n  All my troubles seemed so far away\n  Now it looks as though they\'re here to stay\n  Oh, I believe in yesterday\n\n  Suddenly\n  I\'m not half the man I used to be\n  There\'s a shadow hanging over me\n  Oh, yesterday came suddenly\n\n  Why she had to go\n  I don\'t know, she wouldn\'t say\n  I said something wrong\n  Now I long for yesterday\n\n  Yesterday\n  Love was such an easy game to play\n  Now I need a place to hide away\n  Oh, I believe in yesterday\n\n  Why she had to go\n  I don\'t know, she wouldn\'t say\n  I said something wrong\n  Now I long for yesterday\n\n  Yesterday\n  Love was such an easy game to play\n  Now I need a place to hide away\n  Oh, I believe in yesterday\n\n  Mmm, mmm, mmm, mmm, mmm, mmm-mmm\n'
LRCRED_TTML = '<tt lrc:byModel="true" xmlns="http://www.w3.org/ns/ttml" xmlns:lrc="http://lrc.red/lyric-ttml-internal" xmlns:ttm="http://www.w3.org/ns/ttml#metadata" lrc:timing="Word" xml:lang="en"><head><metadata><ttm:agent type="person" xml:id="v1"/></metadata></head><body dur="2:05.736"><div begin="0:05.423" end="0:22.454"><p begin="0:05.423" end="0:07.334" lrc:key="L1" ttm:agent="v1"><span begin="0:05.423" end="0:05.733">Yes</span><span begin="0:05.733" end="0:05.896">ter</span><span begin="0:05.896" end="0:07.334">day</span></p><p begin="0:08.515" end="0:12.938" lrc:key="L2" ttm:agent="v1"><span begin="0:08.515" end="0:08.855">All</span> <span begin="0:08.855" end="0:09.195">my</span> <span begin="0:09.195" end="0:09.236">trou</span><span begin="0:09.236" end="0:09.795">bles</span> <span begin="0:09.795" end="0:10.151">seemed</span> <span begin="0:10.151" end="0:10.535">so</span> <span begin="0:10.535" end="0:11.297">far</span> <span begin="0:11.297" end="0:11.375">a</span><span begin="0:11.375" end="0:12.938">way</span></p><p begin="0:13.441" end="0:17.117" lrc:key="L3" ttm:agent="v1"><span begin="0:13.441" end="0:13.715">Now</span> <span begin="0:13.715" end="0:14.001">it</span> <span begin="0:14.001" end="0:14.316">looks</span> <span begin="0:14.316" end="0:14.515">as</span> <span begin="0:14.515" end="0:14.994">though</span> <span begin="0:14.994" end="0:15.396">they\'re</span> <span begin="0:15.396" end="0:15.915">here</span> <span begin="0:15.915" end="0:16.136">to</span> <span begin="0:16.136" end="0:17.117">stay</span></p><p begin="0:17.319" end="0:22.454" lrc:key="L4" ttm:agent="v1"><span begin="0:17.319" end="0:17.824">Oh,</span> <span begin="0:17.824" end="0:18.353">I</span> <span begin="0:18.353" end="0:18.725">be</span><span begin="0:18.725" end="0:19.875">lieve</span> <span begin="0:19.875" end="0:20.204">in</span> <span begin="0:20.204" end="0:20.796">yes</span><span begin="0:20.796" end="0:21.155">ter</span><span begin="0:21.155" end="0:22.454">day</span></p></div><div begin="0:22.636" end="0:39.663"><p begin="0:22.636" end="0:24.604" lrc:key="L5" ttm:agent="v1"><span begin="0:22.636" end="0:22.695">Sud</span><span begin="0:22.695" end="0:23.136">den</span><span begin="0:23.136" end="0:24.604">ly</span></p><p begin="0:25.756" end="0:29.605" lrc:key="L6" ttm:agent="v1"><span begin="0:25.756" end="0:26.073">I\'m</span> <span begin="0:26.073" end="0:26.412">not</span> <span begin="0:26.412" end="0:26.715">half</span> <span begin="0:26.715" end="0:26.946">the</span> <span begin="0:26.946" end="0:27.345">man</span> <span begin="0:27.345" end="0:27.664">I</span> <span begin="0:27.664" end="0:28.035">used</span> <span begin="0:28.035" end="0:28.267">to</span> <span begin="0:28.267" end="0:29.605">be</span></p><p begin="0:30.655" end="0:34.386" lrc:key="L7" ttm:agent="v1"><span begin="0:30.655" end="0:30.935">There\'s</span> <span begin="0:30.935" end="0:31.136">a</span> <span begin="0:31.136" end="0:31.155">sha</span><span begin="0:31.155" end="0:31.872">dow</span> <span begin="0:31.872" end="0:31.916">han</span><span begin="0:31.916" end="0:32.399">ging</span> <span begin="0:32.399" end="0:33.075">o</span><span begin="0:33.075" end="0:33.395">ver</span> <span begin="0:33.395" end="0:34.386">me</span></p><p begin="0:34.656" end="0:39.663" lrc:key="L8" ttm:agent="v1"><span begin="0:34.656" end="0:35.093">Oh,</span> <span begin="0:35.093" end="0:35.495">yes</span><span begin="0:35.495" end="0:35.855">ter</span><span begin="0:35.855" end="0:37.037">day</span> <span begin="0:37.037" end="0:37.416">came</span> <span begin="0:37.416" end="0:38.016">sud</span><span begin="0:38.016" end="0:38.435">den</span><span begin="0:38.435" end="0:39.663">ly</span></p></div><div begin="0:39.916" end="0:57.256"><p begin="0:39.916" end="0:43.672" lrc:key="L9" ttm:agent="v1"><span begin="0:39.916" end="0:41.136">Why</span> <span begin="0:41.136" end="0:42.416">she</span> <span begin="0:42.416" end="0:43.035">had</span> <span begin="0:43.035" end="0:43.652">to</span> <span begin="0:43.652" end="0:43.672">go</span></p><p begin="0:44.276" end="0:47.040" lrc:key="L10" ttm:agent="v1"><span begin="0:44.276" end="0:44.605">I</span> <span begin="0:44.605" end="0:45.198">don\'t</span> <span begin="0:45.198" end="0:45.755">know,</span> <span begin="0:45.755" end="0:46.196">she</span> <span begin="0:46.196" end="0:46.715">would</span><span begin="0:46.715" end="0:47.020">n\'t</span> <span begin="0:47.020" end="0:47.040">say</span></p><p begin="0:49.836" end="0:53.556" lrc:key="L11" ttm:agent="v1"><span begin="0:49.836" end="0:51.016">I</span> <span begin="0:51.016" end="0:52.255">said</span> <span begin="0:52.255" end="0:52.895">some</span><span begin="0:52.895" end="0:53.516">thing</span> <span begin="0:53.516" end="0:53.556">wrong</span></p><p begin="0:54.123" end="0:57.256" lrc:key="L12" ttm:agent="v1"><span begin="0:54.123" end="0:54.484">Now</span> <span begin="0:54.484" end="0:54.916">I</span> <span begin="0:54.916" end="0:55.675">long</span> <span begin="0:55.675" end="0:56.000">for</span> <span begin="0:56.000" end="0:56.636">yes</span><span begin="0:56.636" end="0:57.236">ter</span><span begin="0:57.236" end="0:57.256">day</span></p></div><div begin="0:59.711" end="1:17.083"><p begin="0:59.711" end="1:01.656" lrc:key="L13" ttm:agent="v1"><span begin="0:59.711" end="0:59.976">Yes</span><span begin="0:59.976" end="0:59.995">ter</span><span begin="0:59.995" end="1:01.656">day</span></p><p begin="1:02.816" end="1:05.855" lrc:key="L14" ttm:agent="v1"><span begin="1:02.816" end="1:03.175">Love</span> <span begin="1:03.175" end="1:03.485">was</span> <span begin="1:03.485" end="1:03.790">such</span> <span begin="1:03.790" end="1:03.999">an</span> <span begin="1:03.999" end="1:04.395">ea</span><span begin="1:04.395" end="1:04.816">sy</span> <span begin="1:04.816" end="1:05.555">game</span> <span begin="1:05.555" end="1:05.830">to</span> <span begin="1:05.830" end="1:05.855">play</span></p><p begin="1:07.955" end="1:11.660" lrc:key="L15" ttm:agent="v1"><span begin="1:07.955" end="1:08.191">Now</span> <span begin="1:08.191" end="1:08.481">I</span> <span begin="1:08.481" end="1:08.915">need</span> <span begin="1:08.915" end="1:09.155">a</span> <span begin="1:09.155" end="1:09.555">place</span> <span begin="1:09.555" end="1:09.914">to</span> <span begin="1:09.914" end="1:10.545">hide</span> <span begin="1:10.545" end="1:10.850">a</span><span begin="1:10.850" end="1:11.660">way</span></p><p begin="1:11.761" end="1:17.083" lrc:key="L16" ttm:agent="v1"><span begin="1:11.761" end="1:12.335">Oh,</span> <span begin="1:12.335" end="1:13.035">I</span> <span begin="1:13.035" end="1:13.446">be</span><span begin="1:13.446" end="1:14.585">lieve</span> <span begin="1:14.585" end="1:14.933">in</span> <span begin="1:14.933" end="1:15.515">yes</span><span begin="1:15.515" end="1:15.875">ter</span><span begin="1:15.875" end="1:17.083">day</span></p></div><div begin="1:17.415" end="1:34.795"><p begin="1:17.415" end="1:21.226" lrc:key="L17" ttm:agent="v1"><span begin="1:17.415" end="1:18.695">Why</span> <span begin="1:18.695" end="1:19.956">she</span> <span begin="1:19.956" end="1:20.575">had</span> <span begin="1:20.575" end="1:21.206">to</span> <span begin="1:21.206" end="1:21.226">go</span></p><p begin="1:21.718" end="1:24.695" lrc:key="L18" ttm:agent="v1"><span begin="1:21.718" end="1:22.144">I</span> <span begin="1:22.144" end="1:22.647">don\'t</span> <span begin="1:22.647" end="1:23.456">know,</span> <span begin="1:23.456" end="1:23.975">she</span> <span begin="1:23.975" end="1:24.368">would</span><span begin="1:24.368" end="1:24.675">n\'t</span> <span begin="1:24.675" end="1:24.695">say</span></p><p begin="1:27.375" end="1:31.075" lrc:key="L19" ttm:agent="v1"><span begin="1:27.375" end="1:28.535">I</span> <span begin="1:28.535" end="1:29.795">said</span> <span begin="1:29.795" end="1:30.428">some</span><span begin="1:30.428" end="1:31.035">thing</span> <span begin="1:31.035" end="1:31.075">wrong</span></p><p begin="1:31.655" end="1:34.795" lrc:key="L20" ttm:agent="v1"><span begin="1:31.655" end="1:32.015">Now</span> <span begin="1:32.015" end="1:32.377">I</span> <span begin="1:32.377" end="1:33.195">long</span> <span begin="1:33.195" end="1:33.555">for</span> <span begin="1:33.555" end="1:34.135">yes</span><span begin="1:34.135" end="1:34.775">ter</span><span begin="1:34.775" end="1:34.795">day</span></p></div><div begin="1:37.370" end="1:54.683"><p begin="1:37.370" end="1:39.290" lrc:key="L21" ttm:agent="v1"><span begin="1:37.370" end="1:37.655">Yes</span><span begin="1:37.655" end="1:37.855">ter</span><span begin="1:37.855" end="1:39.290">day</span></p><p begin="1:40.495" end="1:43.475" lrc:key="L22" ttm:agent="v1"><span begin="1:40.495" end="1:40.855">Love</span> <span begin="1:40.855" end="1:41.149">was</span> <span begin="1:41.149" end="1:41.456">such</span> <span begin="1:41.456" end="1:41.681">an</span> <span begin="1:41.681" end="1:42.075">ea</span><span begin="1:42.075" end="1:42.475">sy</span> <span begin="1:42.475" end="1:43.175">game</span> <span begin="1:43.175" end="1:43.453">to</span> <span begin="1:43.453" end="1:43.475">play</span></p><p begin="1:45.535" end="1:49.133" lrc:key="L23" ttm:agent="v1"><span begin="1:45.535" end="1:45.775">Now</span> <span begin="1:45.775" end="1:46.060">I</span> <span begin="1:46.060" end="1:46.435">need</span> <span begin="1:46.435" end="1:46.655">a</span> <span begin="1:46.655" end="1:47.115">place</span> <span begin="1:47.115" end="1:47.435">to</span> <span begin="1:47.435" end="1:48.115">hide</span> <span begin="1:48.115" end="1:48.415">a</span><span begin="1:48.415" end="1:49.133">way</span></p><p begin="1:49.520" end="1:54.683" lrc:key="L24" ttm:agent="v1"><span begin="1:49.520" end="1:49.996">Oh,</span> <span begin="1:49.996" end="1:50.596">I</span> <span begin="1:50.596" end="1:50.975">be</span><span begin="1:50.975" end="1:52.108">lieve</span> <span begin="1:52.108" end="1:52.461">in</span> <span begin="1:52.461" end="1:53.055">yes</span><span begin="1:53.055" end="1:53.415">ter</span><span begin="1:53.415" end="1:54.683">day</span></p></div><div begin="1:54.977" end="2:00.768"><p begin="1:54.977" end="2:00.768" lrc:key="L25" ttm:agent="v1"><span begin="1:54.977" end="1:55.675">Mmm,</span> <span begin="1:55.675" end="1:56.435">mmm,</span> <span begin="1:56.435" end="1:57.166">mmm,</span> <span begin="1:57.166" end="1:57.895">mmm,</span> <span begin="1:57.895" end="1:58.730">mmm,</span> <span begin="1:58.730" end="1:58.740">mmm-</span><span begin="1:58.735" end="2:00.768">mmm</span></p></div></body></tt>'
UNISON_TTML = '<tt xmlns="http://www.w3.org/ns/ttml" xmlns:ttm="http://www.w3.org/ns/ttml#metadata" xmlns:ttp="http://www.w3.org/ns/ttml#parameter" xmlns:itunes="http://music.apple.com/lyric-ttml-internal" xmlns:composer="https://composer.betterlyrics.org/ttml" ttp:timeBase="media" xml:lang="en" itunes:timing="Word" composer:timing="Word">\n  <head>\n    <metadata>\n      <ttm:title>Explorer</ttm:title>\n      <composer:meta key="artists" value="Justice &amp; Connan Mockasin"/>\n      <composer:meta key="album" value="Hyperdrama"/>\n      <composer:meta key="isrc" value="FR8EU2300090"/>\n      <composer:meta key="songwriter" value="Gaspard Aug\xe9"/>\n      <composer:meta key="songwriter" value="Xavier de Rosnay"/>\n      <composer:meta key="songwriter" value="Connan Mockasin"/>\n      <ttm:agent xml:id="v1" type="person">\n        <ttm:name>Connan Mockasin</ttm:name>\n      </ttm:agent>\n    </metadata>\n  </head>\n  <body dur="4:09.452">\n    <div>\n      <p begin="2:30.140" end="2:31.738" itunes:key="L1" ttm:agent="v1"><span begin="2:30.140" end="2:30.424">Step</span> <span begin="2:30.424" end="2:30.638">out</span> <span begin="2:30.638" end="2:30.879">through</span> <span begin="2:30.879" end="2:31.018">the</span> <span begin="2:31.018" end="2:31.363">back</span> <span begin="2:31.363" end="2:31.738">door</span></p>\n      <p begin="2:33.757" end="2:37.159" itunes:key="L2" ttm:agent="v1"><span begin="2:33.757" end="2:33.963">No</span><span begin="2:33.963" end="2:34.254">thing</span> <span begin="2:34.254" end="2:34.529">but</span> <span begin="2:34.529" end="2:34.924">plain</span> <span begin="2:34.924" end="2:35.156">blue</span> <span begin="2:35.156" end="2:35.654">sand,</span> <span begin="2:36.546" end="2:36.738">in</span> <span begin="2:36.738" end="2:37.159">sight</span></p>\n      <p begin="2:39.451" end="2:43.413" itunes:key="L3" ttm:agent="v1"><span begin="2:39.451" end="2:40.080">Flat,</span> <span begin="2:42.424" end="2:43.413">nasty</span></p>\n      <p begin="2:46.023" end="2:51.283" itunes:key="L4" ttm:agent="v1"><span begin="2:46.023" end="2:46.449">But</span> <span begin="2:47.462" end="2:47.854">what\'s</span> <span begin="2:47.854" end="2:48.218">that</span> <span begin="2:48.218" end="2:48.345">in</span> <span begin="2:48.345" end="2:48.554">the</span> <span begin="2:48.554" end="2:49.110">distance</span> <span begin="2:49.110" end="2:49.577">looking</span> <span begin="2:49.788" end="2:50.351">lonesome</span> <span begin="2:50.351" end="2:50.471">on</span> <span begin="2:50.471" end="2:50.574">the</span> <span begin="2:50.574" end="2:51.283">horizon</span></p>\n      <p begin="2:54.568" end="2:56.799" itunes:key="L5" ttm:agent="v1"><span begin="2:54.568" end="2:54.846">Walk</span> <span begin="2:54.846" end="2:55.189">closer</span> <span begin="2:55.868" end="2:55.984">to</span> <span begin="2:55.984" end="2:56.077">get</span> <span begin="2:56.077" end="2:56.179">a</span> <span begin="2:56.179" end="2:56.588">better</span> <span begin="2:56.588" end="2:56.799">look</span></p>\n      <p begin="2:58.097" end="3:01.975" itunes:key="L6" ttm:agent="v1"><span begin="2:58.097" end="2:58.538">It\'s</span> <span begin="2:58.538" end="2:59.351">tall,</span> <span begin="3:00.442" end="3:00.698">ten</span> <span begin="3:00.698" end="3:01.404">stories</span> <span begin="3:01.404" end="3:01.975">tall</span></p>\n      <p begin="3:03.554" end="3:07.131" itunes:key="L7" ttm:agent="v1"><span begin="3:03.554" end="3:03.809">Some</span> <span begin="3:03.809" end="3:04.006">kind</span> <span begin="3:04.006" end="3:04.204">of</span> <span begin="3:04.204" end="3:04.561">dog-</span><span begin="3:04.561" end="3:04.975">thing</span> <span begin="3:05.342" end="3:05.926">standing</span> <span begin="3:05.926" end="3:06.131">on</span> <span begin="3:06.131" end="3:06.340">all</span> <span begin="3:06.340" end="3:07.131">fours</span></p>\n      <p begin="3:09.777" end="3:13.849" itunes:key="L8" ttm:agent="v1"><span begin="3:09.777" end="3:10.102">Feels</span> <span begin="3:10.102" end="3:10.798">warm,</span> <span begin="3:12.633" end="3:13.116">feels</span> <span begin="3:13.116" end="3:13.849">okay</span></p>\n      <p begin="3:15.814" end="3:17.412" itunes:key="L9" ttm:agent="v1"><span begin="3:15.814" end="3:15.983">Well</span> <span begin="3:15.983" end="3:16.186">I</span> <span begin="3:16.186" end="3:16.301">have</span> <span begin="3:16.301" end="3:16.617">to</span> <span begin="3:16.617" end="3:16.828">wait</span> <span begin="3:16.828" end="3:16.992">and</span> <span begin="3:16.992" end="3:17.412">see</span></p>\n      <p begin="3:18.902" end="3:21.740" itunes:key="L10" ttm:agent="v1"><span begin="3:18.902" end="3:19.356">When</span> <span begin="3:19.356" end="3:19.459">I</span> <span begin="3:19.459" end="3:19.692">look</span> <span begin="3:19.692" end="3:20.458">into</span> <span begin="3:20.458" end="3:20.806">the</span> <span begin="3:20.806" end="3:21.425">par</span><span begin="3:21.425" end="3:21.740">ty</span></p>\n      <p begin="3:22.362" end="3:25.520" itunes:key="L11" ttm:agent="v1"><span begin="3:22.362" end="3:22.572">The</span> <span begin="3:22.572" end="3:23.198">sharing</span> <span begin="3:23.198" end="3:23.569">of</span> <span begin="3:23.569" end="3:23.877">the</span> <span begin="3:23.877" end="3:24.521">bed</span> <span begin="3:24.521" end="3:25.520">door</span></p>\n      <p begin="3:25.520" end="3:27.897" itunes:key="L12" ttm:agent="v1"><span begin="3:25.520" end="3:25.891">I</span> <span begin="3:25.891" end="3:26.216">can</span> <span begin="3:26.216" end="3:26.611">feel</span> <span begin="3:26.611" end="3:27.029">the</span> <span begin="3:27.029" end="3:27.424">moon</span><span begin="3:27.424" end="3:27.897">light</span></p>\n      <p begin="3:28.326" end="3:31.673" itunes:key="L13" ttm:agent="v1"><span begin="3:28.326" end="3:28.518">Where</span> <span begin="3:28.518" end="3:28.631">the</span> <span begin="3:28.631" end="3:29.254">shadows</span> <span begin="3:29.254" end="3:29.611">look</span> <span begin="3:29.611" end="3:30.048">like</span> <span begin="3:30.048" end="3:31.673">veins</span></p>\n      <p begin="3:31.859" end="3:34.058" itunes:key="L14" ttm:agent="v1"><span begin="3:31.859" end="3:32.045">I</span> <span begin="3:32.045" end="3:32.366">can</span> <span begin="3:32.366" end="3:32.788">hear</span> <span begin="3:32.788" end="3:33.159">the</span> <span begin="3:33.159" end="3:33.716">boo</span><span begin="3:33.716" end="3:34.058">ty</span></p>\n      <p begin="3:34.645" end="3:38.721" itunes:key="L15" ttm:agent="v1"><span begin="3:34.645" end="3:34.810">It\'s</span> <span begin="3:34.810" end="3:35.307">slapping</span> <span begin="3:35.307" end="3:35.853">through</span> <span begin="3:35.853" end="3:36.201">my</span> <span begin="3:36.201" end="3:38.721">brain</span></p>\n      <p begin="3:39.168" end="3:42.346" itunes:key="L16" ttm:agent="v1"><span begin="3:39.168" end="3:39.563">We\'re</span> <span begin="3:39.563" end="3:39.870">all,</span> <span begin="3:39.870" end="3:40.218">we\'re</span> <span begin="3:40.218" end="3:40.590">all,</span> <span begin="3:40.590" end="3:40.940">we\'re</span> <span begin="3:40.940" end="3:41.240">all</span> <span begin="3:41.240" end="3:42.346">redundant</span></p>\n    </div>\n  </body>\n</tt>'
LYRICSPLUS_JSON = '{"type":"Word","KpoeTools":"1.0-LPlusBcknd","metadata":{"source":"QQ Music","songWriters":[],"leadingSilence":"0.000","songParts":[{"name":"","time":0,"duration":114802}]},"lyrics":[{"time":0,"duration":1420,"text":"Yesterday (Remastered 2009) - The Beatles","syllabus":[{"time":0,"duration":311,"text":"Yesterday"},{"time":311,"duration":35,"text":" "},{"time":346,"duration":34,"text":"("},{"time":380,"duration":347,"text":"Remastered"},{"time":727,"duration":34,"text":" "},{"time":761,"duration":139,"text":"2009"},{"time":900,"duration":35,"text":")"},{"time":935,"duration":34,"text":" "},{"time":969,"duration":35,"text":"-"},{"time":1004,"duration":35,"text":" "},{"time":1039,"duration":103,"text":"The"},{"time":1142,"duration":35,"text":" "},{"time":1177,"duration":243,"text":"Beatles"}],"element":{"key":"","songPartIndex":0}},{"time":5716,"duration":1204,"text":"Yesterday","syllabus":[{"time":5716,"duration":1204,"text":"Yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":8772,"duration":3622,"text":"All my troubles seemed so far away","syllabus":[{"time":8772,"duration":206,"text":"All "},{"time":8978,"duration":290,"text":"my "},{"time":9268,"duration":638,"text":"troubles "},{"time":9906,"duration":303,"text":"seemed "},{"time":10209,"duration":336,"text":"so "},{"time":10545,"duration":830,"text":"far "},{"time":11375,"duration":1019,"text":"away"}],"element":{"key":"","songPartIndex":0}},{"time":13674,"duration":3273,"text":"Now it looks as though they\'re here to stay","syllabus":[{"time":13674,"duration":222,"text":"Now "},{"time":13896,"duration":179,"text":"it "},{"time":14075,"duration":309,"text":"looks "},{"time":14384,"duration":247,"text":"as "},{"time":14631,"duration":505,"text":"though "},{"time":15136,"duration":433,"text":"they\'re "},{"time":15569,"duration":525,"text":"here "},{"time":16094,"duration":184,"text":"to "},{"time":16278,"duration":669,"text":"stay"}],"element":{"key":"","songPartIndex":0}},{"time":17468,"duration":4835,"text":"Oh I believe in yesterday","syllabus":[{"time":17468,"duration":283,"text":"Oh "},{"time":17751,"duration":726,"text":"I "},{"time":18477,"duration":1478,"text":"believe "},{"time":19955,"duration":277,"text":"in "},{"time":20232,"duration":2071,"text":"yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":22855,"duration":1194,"text":"Suddenly","syllabus":[{"time":22855,"duration":1194,"text":"Suddenly"}],"element":{"key":"","songPartIndex":0}},{"time":26000,"duration":3016,"text":"I\'m not half the man I used to be","syllabus":[{"time":26000,"duration":197,"text":"I\'m "},{"time":26197,"duration":268,"text":"not "},{"time":26465,"duration":325,"text":"half "},{"time":26790,"duration":241,"text":"the "},{"time":27031,"duration":465,"text":"man "},{"time":27496,"duration":233,"text":"I "},{"time":27729,"duration":301,"text":"used "},{"time":28030,"duration":240,"text":"to "},{"time":28270,"duration":746,"text":"be"}],"element":{"key":"","songPartIndex":0}},{"time":30874,"duration":3283,"text":"There\'s a shadow hanging over me","syllabus":[{"time":30874,"duration":217,"text":"There\'s "},{"time":31091,"duration":210,"text":"a "},{"time":31301,"duration":733,"text":"shadow "},{"time":32034,"duration":426,"text":"hanging "},{"time":32460,"duration":1141,"text":"over "},{"time":33601,"duration":556,"text":"me"}],"element":{"key":"","songPartIndex":0}},{"time":34884,"duration":4593,"text":"Oh yesterday came suddenly","syllabus":[{"time":34884,"duration":264,"text":"Oh "},{"time":35148,"duration":2119,"text":"yesterday "},{"time":37267,"duration":269,"text":"came "},{"time":37536,"duration":1941,"text":"suddenly"}],"element":{"key":"","songPartIndex":0}},{"time":40155,"duration":5634,"text":"Why she had to go I don\'t know","syllabus":[{"time":40155,"duration":1066,"text":"Why "},{"time":41221,"duration":1279,"text":"she "},{"time":42500,"duration":430,"text":"had "},{"time":42930,"duration":616,"text":"to "},{"time":43546,"duration":606,"text":"go "},{"time":44152,"duration":362,"text":"I "},{"time":44514,"duration":588,"text":"don\'t "},{"time":45102,"duration":687,"text":"know"}],"element":{"key":"","songPartIndex":0}},{"time":45797,"duration":2646,"text":"She wouldn\'t say","syllabus":[{"time":45797,"duration":191,"text":"She "},{"time":45988,"duration":1015,"text":"wouldn\'t "},{"time":47003,"duration":1440,"text":"say"}],"element":{"key":"","songPartIndex":0}},{"time":49991,"duration":4177,"text":"I said something wrong","syllabus":[{"time":49991,"duration":1076,"text":"I "},{"time":51067,"duration":1271,"text":"said "},{"time":52338,"duration":1141,"text":"something "},{"time":53479,"duration":689,"text":"wrong"}],"element":{"key":"","songPartIndex":0}},{"time":54442,"duration":4984,"text":"Now I long for yesterday","syllabus":[{"time":54442,"duration":298,"text":"Now "},{"time":54740,"duration":198,"text":"I "},{"time":54938,"duration":849,"text":"long "},{"time":55787,"duration":275,"text":"for "},{"time":56062,"duration":3364,"text":"yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":59995,"duration":936,"text":"Yesterday","syllabus":[{"time":59995,"duration":936,"text":"Yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":63030,"duration":4209,"text":"Love was such an easy game to play","syllabus":[{"time":63030,"duration":211,"text":"Love "},{"time":63241,"duration":225,"text":"was "},{"time":63466,"duration":370,"text":"such "},{"time":63836,"duration":266,"text":"an "},{"time":64102,"duration":803,"text":"easy "},{"time":64905,"duration":962,"text":"game "},{"time":65867,"duration":215,"text":"to "},{"time":66082,"duration":1157,"text":"play"}],"element":{"key":"","songPartIndex":0}},{"time":68155,"duration":3350,"text":"Now I need a place to hide away","syllabus":[{"time":68155,"duration":237,"text":"Now "},{"time":68392,"duration":185,"text":"I "},{"time":68577,"duration":407,"text":"need "},{"time":68984,"duration":189,"text":"a "},{"time":69173,"duration":412,"text":"place "},{"time":69585,"duration":289,"text":"to "},{"time":69874,"duration":758,"text":"hide "},{"time":70632,"duration":873,"text":"away"}],"element":{"key":"","songPartIndex":0}},{"time":71877,"duration":5134,"text":"Oh I believe in yesterday","syllabus":[{"time":71877,"duration":387,"text":"Oh "},{"time":72264,"duration":950,"text":"I "},{"time":73214,"duration":1545,"text":"believe "},{"time":74759,"duration":199,"text":"in "},{"time":74958,"duration":2053,"text":"yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":77757,"duration":5588,"text":"Why she had to go I don\'t know","syllabus":[{"time":77757,"duration":959,"text":"Why "},{"time":78716,"duration":1227,"text":"she "},{"time":79943,"duration":491,"text":"had "},{"time":80434,"duration":631,"text":"to "},{"time":81065,"duration":559,"text":"go "},{"time":81624,"duration":335,"text":"I "},{"time":81959,"duration":544,"text":"don\'t "},{"time":82503,"duration":842,"text":"know"}],"element":{"key":"","songPartIndex":0}},{"time":83353,"duration":2303,"text":"She wouldn\'t say","syllabus":[{"time":83353,"duration":298,"text":"She "},{"time":83651,"duration":902,"text":"wouldn\'t "},{"time":84553,"duration":1103,"text":"say"}],"element":{"key":"","songPartIndex":0}},{"time":87607,"duration":4049,"text":"I said something wrong","syllabus":[{"time":87607,"duration":965,"text":"I "},{"time":88572,"duration":1291,"text":"said "},{"time":89863,"duration":1127,"text":"something "},{"time":90990,"duration":666,"text":"wrong"}],"element":{"key":"","songPartIndex":0}},{"time":91919,"duration":3752,"text":"Now I long for yesterday","syllabus":[{"time":91919,"duration":328,"text":"Now "},{"time":92247,"duration":174,"text":"I "},{"time":92421,"duration":702,"text":"long "},{"time":93123,"duration":408,"text":"for "},{"time":93531,"duration":2140,"text":"yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":97769,"duration":1048,"text":"Yesterday","syllabus":[{"time":97769,"duration":1048,"text":"Yesterday"}],"element":{"key":"","songPartIndex":0}},{"time":100721,"duration":3706,"text":"Love was such an easy game to play","syllabus":[{"time":100721,"duration":233,"text":"Love "},{"time":100954,"duration":243,"text":"was "},{"time":101197,"duration":286,"text":"such "},{"time":101483,"duration":271,"text":"an "},{"time":101754,"duration":759,"text":"easy "},{"time":102513,"duration":667,"text":"game "},{"time":103180,"duration":294,"text":"to "},{"time":103474,"duration":953,"text":"play"}],"element":{"key":"","songPartIndex":0}},{"time":105765,"duration":2962,"text":"Now I need a place to hide away","syllabus":[{"time":105765,"duration":229,"text":"Now "},{"time":105994,"duration":157,"text":"I "},{"time":106151,"duration":406,"text":"need "},{"time":106557,"duration":199,"text":"a "},{"time":106756,"duration":333,"text":"place "},{"time":107089,"duration":209,"text":"to "},{"time":107298,"duration":952,"text":"hide "},{"time":108250,"duration":477,"text":"away"}],"element":{"key":"","songPartIndex":0}},{"time":109493,"duration":5309,"text":"Oh I believe in yesterday","syllabus":[{"time":109493,"duration":548,"text":"Oh "},{"time":110041,"duration":637,"text":"I "},{"time":110678,"duration":1497,"text":"believe "},{"time":112175,"duration":225,"text":"in "},{"time":112400,"duration":2402,"text":"yesterday"}],"element":{"key":"","songPartIndex":0}}],"cached":"Database","processingTime":{"timeElapsed":5,"lastProcessed":1796388240905,"totalElapsedMs":4,"winnerSource":"qq","sourcesStatus":{"apple":{"status":"SKIP"},"deezer":{"status":"SKIP"},"lyricsplus":{"status":"SKIP"},"musixmatch":{"status":"SKIP"},"musixmatch-word":{"status":"SKIP"},"qq":{"status":"OK"}},"selectedSongMetadata":{"source":"QQ Music","title":"Yesterday","artist":"The Beatles","album":"La Folie","duration":125,"songPlatformId":"004bEn504X4i8M"}}}\n'

MINIMAL_TTML = (
    '<tt><body><div>'
    '<p begin="0:05.423" end="0:07.334">'
    '<span begin="0:05.423" end="0:05.733">Yes</span>'
    '<span>ter</span>'
    '<span begin="0:05.896" end="0:07.334">day &amp; more</span>'
    '</p></div></body></tt>'
)

OPENLYRICS_XML = (
    '<song><lyrics><paragraph>'
    '<line><text>Amazing grace how sweet the sound</text></line>'
    '<line>That saved a wretch like me</line>'
    '<line><chords>C G</chords><text>I once was lost</text>'
    '<translation>Translation here</translation></line>'
    '</paragraph></lyrics></song>'
)

NETEASE_YRC = """[0,0](0,0,0) 作词 : 唐恬
[0,0](0,0,0) 作曲 : 钱雷
[0,0](0,0,0) 编曲 : 钱雷
[0,0](0,0,0) 制作人 : 钱雷
[0,0](0,0,0) 吉他 : 高飞
[0,0](0,0,0) 人声录音 : 利伟明
[0,0](0,0,0) 人声录音室 : 雅旺录音室
[0,0](0,0,0) 人声编辑 : 汝文博
[0,0](0,0,0) 混音 : 周天澈
[0,0](0,0,0) 母带 : 周天澈
[1,4890](1,270,0)词(270,270,0)版(540,270,0)权(810,270,0)管(1080,270,0)理(1350,270,0)方(1620,270,0)：(1890,270,0)北(2160,270,0)京(2430,270,0)梦(2700,270,0)织(2970,270,0)音(3240,270,0)传(3510,270,0)媒(3780,270,0)有(4050,270,0)限(4320,280,0)公(4600,290,0)司
[4890,6250](4890,270,0)曲(5160,270,0)版(5430,270,0)权(5700,270,0)管(5970,270,0)理(6240,270,0)方(6510,270,0)：(6780,270,0)索(7050,270,0)尼(7320,270,0)音(7590,270,0)乐(7860,270,0)版(8130,270,0)权(8400,270,0)代(8670,270,0)理(8940,270,0)（(9210,270,0)北(9480,270,0)京(9750,270,0)）(10020,270,0)有(10290,270,0)限(10560,290,0)公(10850,290,0)司
[11140,3260](11140,270,0)录(11410,270,0)音(11680,270,0)作(11950,270,0)品(12220,270,0)及(12490,270,0)MV(12760,270,0)版(13030,270,0)权(13300,270,0)：(13570,270,0)EAS (13840,270,0)MUSIC (14110,290,0)LTD
[14400,5160](14400,270,0)联(14670,270,0)合(14940,270,0)出(15210,270,0)品(15480,270,0)：(15750,270,0)拳(16020,270,0)头(16290,270,0)游(16560,270,0)戏(16830,270,0)/(17100,270,0)腾(17370,270,0)讯(17640,270,0)游(17910,270,0)戏(18180,270,0)/(18450,270,0)腾(18720,270,0)讯(18990,280,0)视(19270,290,0)频
[19560,2750](19560,270,0)出(19830,270,0)品(20100,270,0)监(20370,270,0)制(20640,270,0)：(20910,270,0)霍(21180,270,0)锦 (21450,270,0)卢(21720,270,0)泓(21990,320,0)宇
[22310,4300](22310,2880,0)都 (25190,310,0)是(25500,290,0)勇(25790,230,0)敢(26020,590,0)的
[28570,5400](28570,250,0)你(28820,200,0)额(29020,220,0)头(29240,180,0)的(29420,290,0)伤(29710,700,0)口 (30410,250,0)你(30660,660,0)的 (31320,200,0)不(31520,720,0)同 (32240,220,0)你(32460,500,0)犯(32960,360,0)的(33320,650,0)错
[37070,4690](37070,3000,0)都 (40070,270,0)不(40340,220,0)必(40560,190,0)隐(40750,1010,0)藏
[43330,5800](43330,230,0)你(43560,240,0)破(43800,220,0)旧(44020,200,0)的(44220,280,0)玩(44500,650,0)偶 (45150,290,0)你(45440,610,0)的 (46050,260,0)面(46310,690,0)具 (47000,280,0)你(47280,430,0)的(47710,460,0)自(48170,960,0)我
[51810,4730](51810,270,0)他(52080,160,0)们(52240,740,0)说 (52980,290,0)要(53270,230,0)带(53500,200,0)着(53700,410,0)光 (54110,280,0)驯(54390,220,0)服(54610,280,0)每(54890,180,0)一(55070,230,0)头(55300,450,0)怪(55750,790,0)兽
[58740,5690](58740,270,0)他(59010,150,0)们(59160,740,0)说 (59900,230,0)要(60130,270,0)缝(60400,230,0)好(60630,260,0)你(60890,130,0)的(61020,670,0)伤 (61690,330,0)没(62020,280,0)有(62300,330,0)人(62630,390,0)爱(63020,620,0)小(63640,790,0)丑
[65930,3050](65930,200,0)为(66130,250,0)何(66380,230,0)孤(66610,640,0)独 (67250,290,0)不(67540,670,0)可 (68210,280,0)光(68490,490,0)荣
[69180,3730](69180,210,0)人(69390,230,0)只(69620,250,0)有(69870,210,0)不(70080,220,0)完(70300,620,0)美 (70920,330,0)值(71250,640,0)得(71890,220,0)歌(72110,800,0)颂
[73420,5070](73420,310,0)谁(73730,220,0)说(73950,500,0)污(74450,440,0)泥(74890,400,0)满(75290,570,0)身(75860,660,0)的(76520,190,0)不(76710,580,0)算(77290,270,0)英(77560,930,0)雄
[80900,1970](80900,260,0)爱(81160,210,0)你(81370,220,0)孤(81590,230,0)身(81820,310,0)走(82130,150,0)暗(82280,590,0)巷
[82870,1840](82870,150,0)爱(83020,220,0)你(83240,240,0)不(83480,240,0)跪(83720,210,0)的(83930,230,0)模(84160,550,0)样
[84710,1750](84710,150,0)爱(84860,230,0)你(85090,240,0)对(85330,230,0)峙(85560,220,0)过(85780,210,0)绝(85990,470,0)望
[86460,1700](86460,240,0)不(86700,210,0)肯(86910,540,0)哭(87450,380,0)一(87830,330,0)场
[88310,1810](88310,220,0)爱(88530,230,0)你(88760,260,0)破(89020,240,0)烂(89260,200,0)的(89460,210,0)衣(89670,450,0)裳
[90120,1720](90120,290,0)却(90410,190,0)敢(90600,280,0)堵(90880,250,0)命(91130,210,0)运(91340,180,0)的(91520,320,0)枪
[92010,1780](92010,230,0)爱(92240,220,0)你(92460,240,0)和(92700,220,0)我(92920,240,0)那(93160,210,0)么(93370,420,0)像
[93790,1730](93790,290,0)缺(94080,230,0)口(94310,530,0)都(94840,410,0)一(95250,270,0)样
[95520,3850](95520,580,0)去(96100,270,0)吗(96370,340,0)？(96710,380,0)配(97090,430,0)吗(97520,210,0)？(97730,270,0)这(98000,230,0)褴(98230,260,0)褛(98490,230,0)的(98720,230,0)披(98950,420,0)风
[99370,3670](99370,360,0)战(99730,360,0)吗(100090,350,0)？(100440,540,0)战(100980,260,0)啊(101240,180,0)！(101420,260,0)以(101680,270,0)最(101950,190,0)卑(102140,270,0)微(102410,160,0)的(102570,470,0)梦
[103040,5250](103040,260,0)致(103300,160,0)那(103460,340,0)黑(103800,620,0)夜(104420,530,0)中(104950,190,0)的(105140,700,0)呜(105840,350,0)咽(106190,610,0)与(106800,220,0)怒(107020,1270,0)吼
[110330,5290](110330,350,0)谁(110680,250,0)说(110930,460,0)站(111390,400,0)在(111790,400,0)光(112190,400,0)里(112590,640,0)的(113230,380,0)才(113610,390,0)算(114000,340,0)英(114340,1280,0)雄
[128880,5210](128880,320,0)他(129200,120,0)们(129320,770,0)说 (130090,180,0)要(130270,320,0)戒(130590,170,0)了(130760,300,0)你(131060,140,0)的(131200,490,0)狂 (131690,240,0)就(131930,200,0)像(132130,310,0)擦(132440,200,0)掉(132640,220,0)了(132860,430,0)污(133290,800,0)垢
[136250,5920](136250,310,0)他(136560,120,0)们(136680,720,0)说 (137400,270,0)要(137670,260,0)顺(137930,210,0)台(138140,210,0)阶(138350,180,0)而(138530,900,0)上 (139430,100,0)而(139530,270,0)代(139800,180,0)价(139980,250,0)是(140230,430,0)低(140660,1510,0)头
[143500,3010](143500,190,0)那(143690,260,0)就(143950,170,0)让(144120,750,0)我 (144870,200,0)不(145070,600,0)可 (145670,330,0)乘(146000,510,0)风
[146670,3950](146670,250,0)你(146920,240,0)一(147160,170,0)样(147330,340,0)骄(147670,150,0)傲(147820,680,0)着 (148500,250,0)那(148750,690,0)种(149440,260,0)孤(149700,920,0)勇
[150980,7180](150980,290,0)谁(151270,250,0)说(151520,360,0)对(151880,570,0)弈(152450,430,0)平(152880,510,0)凡(153390,640,0)的(154030,200,0)不(154230,370,0)算(154600,500,0)英(155100,3060,0)雄
[158470,1940](158470,230,0)爱(158700,230,0)你(158930,200,0)孤(159130,280,0)身(159410,280,0)走(159690,150,0)暗(159840,570,0)巷
[160410,1570](160410,150,0)爱(160560,240,0)你(160800,220,0)不(161020,230,0)跪(161250,230,0)的(161480,230,0)模(161710,270,0)样
[162190,1820](162190,220,0)爱(162410,250,0)你(162660,230,0)对(162890,200,0)峙(163090,240,0)过(163330,200,0)绝(163530,480,0)望
[164010,1600](164010,230,0)不(164240,210,0)肯(164450,530,0)哭(164980,400,0)一(165380,230,0)场
[165880,1770](165880,200,0)爱(166080,250,0)你(166330,220,0)破(166550,250,0)烂(166800,210,0)的(167010,210,0)衣(167220,430,0)裳
[167650,1690](167650,300,0)却(167950,210,0)敢(168160,250,0)堵(168410,210,0)命(168620,250,0)运(168870,190,0)的(169060,280,0)枪
[169520,1830](169520,270,0)爱(169790,230,0)你(170020,230,0)和(170250,220,0)我(170470,250,0)那(170720,190,0)么(170910,440,0)像
[171350,1710](171350,290,0)缺(171640,230,0)口(171870,520,0)都(172390,430,0)一(172820,240,0)样
[173220,3680](173220,400,0)去(173620,540,0)吗(174160,260,0)？(174420,210,0)配(174630,390,0)吗(175020,280,0)？(175300,240,0)这(175540,220,0)褴(175760,260,0)褛(176020,220,0)的(176240,230,0)披(176470,430,0)风
[176900,3690](176900,360,0)战(177260,570,0)吗(177830,200,0)？(178030,360,0)战(178390,390,0)啊(178780,230,0)！(179010,220,0)以(179230,250,0)最(179480,200,0)卑(179680,280,0)微(179960,170,0)的(180130,460,0)梦
[180590,4220](180590,260,0)致(180850,220,0)那(181070,260,0)黑(181330,640,0)夜(181970,530,0)中(182500,180,0)的(182680,720,0)呜(183400,340,0)咽(183740,590,0)与(184330,230,0)怒(184560,250,0)吼
[187900,4390](187900,320,0)谁(188220,240,0)说(188460,470,0)站(188930,410,0)在(189340,390,0)光(189730,380,0)里(190110,660,0)的(190770,350,0)才(191120,420,0)算(191540,340,0)英(191880,410,0)雄
[193090,5260](193090,100,0)你(193190,350,0)的(193540,480,0)斑(194020,1330,0)驳 (195350,40,0)与(195390,260,0)众(195650,280,0)不(195930,2420,0)同
[200040,6530](200040,544,0)你(200584,544,0)的(201128,544,0)沉(201672,544,0)默 (202216,544,0)震(202760,544,0)耳(203304,544,0)欲(203848,544,0)聋 (204392,544,0)You (204936,544,0)Are (205480,544,0)The (206024,546,0)Hero
[206570,1850](206570,160,0)爱(206730,210,0)你(206940,210,0)孤(207150,270,0)身(207420,240,0)走(207660,170,0)暗(207830,590,0)巷
[208420,1570](208420,150,0)爱(208570,210,0)你(208780,230,0)不(209010,240,0)跪(209250,220,0)的(209470,230,0)模(209700,290,0)样
[210190,1820](210190,210,0)爱(210400,260,0)你(210660,210,0)对(210870,220,0)峙(211090,230,0)过(211320,200,0)绝(211520,490,0)望
[212010,1900](212010,220,0)不(212230,200,0)肯(212430,510,0)哭(212940,420,0)一(213360,190,0)场 (213550,0,0)（(213550,60,0)You (213610,80,0)Are (213690,60,0)The (213750,120,0)Hero(213870,40,0)）
[213910,1650](213910,200,0)爱(214110,230,0)你(214340,210,0)来(214550,160,0)自(214710,300,0)于(215010,220,0)蛮(215230,330,0)荒
[215560,1880](215560,360,0)一(215920,250,0)生(216170,210,0)不(216380,220,0)借(216600,280,0)谁(216880,230,0)的(217110,330,0)光
[217510,1840](217510,280,0)你(217790,200,0)将(217990,270,0)造(218260,240,0)你(218500,190,0)的(218690,260,0)城(218950,400,0)邦
[219350,1830](219350,290,0)在(219640,170,0)废(219810,480,0)墟(220290,420,0)之(220710,470,0)上
[221180,3730](221180,430,0)去(221610,740,0)吗(222350,0,0)？(222350,390,0)去(222740,70,0)啊(222810,530,0)！(223340,200,0)以(223540,240,0)最(223780,200,0)卑(223980,270,0)微(224250,160,0)的(224410,500,0)梦
[224910,3680](224910,360,0)战(225270,560,0)吗(225830,170,0)？(226000,440,0)战(226440,270,0)啊(226710,310,0)！(227020,190,0)以(227210,270,0)最(227480,190,0)孤(227670,290,0)高(227960,180,0)的(228140,450,0)梦
[228590,4250](228590,250,0)致(228840,160,0)那(229000,300,0)黑(229300,660,0)夜(229960,540,0)中(230500,170,0)的(230670,700,0)呜(231370,420,0)咽(231790,570,0)与(232360,180,0)怒(232540,300,0)吼
[235780,5470](235780,430,0)谁(236210,260,0)说(236470,460,0)站(236930,420,0)在(237350,360,0)光(237710,400,0)里(238110,670,0)的(238780,370,0)才(239150,390,0)算(239540,380,0)英(239920,1330,0)雄
"""


def run_js(body):
    script = "const P = require(" + json.dumps(str(MODULE)) + ");\n" + body
    res = subprocess.run([REAL_NODE, "-e", script], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def call(fn, *args):
    body = "process.stdout.write(JSON.stringify(P." + fn + "(" + ",".join(json.dumps(a) for a in args) + ")));"
    return run_js(body)


class LyricsParseTests(unittest.TestCase):
    def setUp(self):
        if not REAL_NODE:
            self.skipTest("node is not available")

    def test_lrclib_yaml(self):
        lines = call("parseLyricsFileYaml", LRCLIB_YAML)
        self.assertEqual(len(lines), 20)
        self.assertAlmostEqual(lines[0]["time"], 4.62, places=2)
        self.assertEqual(lines[0]["text"], "Yesterday, all my troubles seemed so far away")
        self.assertGreaterEqual(len(lines[0]["words"]), 2)
        times = [w["time"] for w in lines[0]["words"]]
        self.assertEqual(times, sorted(times))
        for w in lines[0]["words"]:
            self.assertGreaterEqual(w["endTime"], w["time"])
        self.assertEqual(call("qualityTier", lines), 1)

    def test_lrcred_yaml(self):
        lines = call("parseLyricsFileYaml", LRCRED_YAML)
        self.assertEqual(len(lines), 25)
        self.assertAlmostEqual(lines[0]["time"], 5.423, places=2)
        self.assertEqual(lines[0]["text"], "Yesterday")
        self.assertGreaterEqual(len(lines[0]["words"]), 2)
        times = [w["time"] for w in lines[0]["words"]]
        self.assertEqual(times, sorted(times))
        for w in lines[0]["words"]:
            self.assertGreaterEqual(w["endTime"], w["time"])
        self.assertEqual(call("qualityTier", lines), 1)

    def test_lrcred_ttml(self):
        lines = call("parseTtml", LRCRED_TTML)
        self.assertEqual(len(lines), 25)
        self.assertAlmostEqual(lines[0]["time"], 5.423, places=2)
        self.assertEqual([w["text"] for w in lines[0]["words"]], ["Yes", "ter", "day"])
        times = [w["time"] for w in lines[0]["words"]]
        self.assertEqual(times, sorted(times))

    def test_unison_ttml(self):
        lines = call("parseTtml", UNISON_TTML)
        self.assertGreaterEqual(len(lines), 1)
        self.assertTrue(any(len(line["words"]) > 0 for line in lines))

    def test_minimal_ttml_inherit_and_entities(self):
        lines = call("parseTtml", MINIMAL_TTML)
        self.assertEqual(len(lines), 1)
        self.assertAlmostEqual(lines[0]["time"], 5.423, places=3)
        self.assertEqual(lines[0]["text"], "Yesterday & more")
        words = lines[0]["words"]
        self.assertEqual([w["text"] for w in words], ["Yes", "ter", "day & more"])
        self.assertAlmostEqual(words[1]["time"], 5.423, places=3)
        self.assertAlmostEqual(words[1]["endTime"], 5.896, places=3)

    def test_lyricsplus_json(self):
        raw = json.loads(LYRICSPLUS_JSON)
        lines = call("parseLyricsPlusJson", raw)
        self.assertEqual(len(lines), len(raw["lyrics"]))
        self.assertEqual(lines[0]["time"], raw["lyrics"][0]["time"] / 1000)
        self.assertEqual(lines[0]["text"], raw["lyrics"][0]["text"])
        syllabus = [t for t in raw["lyrics"][0]["syllabus"] if t.get("text", "") != ""]
        self.assertEqual(len(lines[0]["words"]), len(syllabus))
        for got, src in zip(lines[0]["words"], syllabus):
            self.assertEqual(got["text"], src["text"])
            self.assertAlmostEqual(got["time"], src["time"] / 1000)
            self.assertAlmostEqual(got["endTime"], (src["time"] + src["duration"]) / 1000)

    def test_lyricsplus_string_and_invalid(self):
        lines = call("parseLyricsPlusJson", LYRICSPLUS_JSON)
        self.assertEqual(len(lines), 25)
        self.assertEqual(call("parseLyricsPlusJson", "{not json"), [])

    def test_openlyrics_plain(self):
        lines = call("parseOpenLyricsXml", OPENLYRICS_XML)
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertEqual(line["time"], -1)
            self.assertEqual(line["words"], [])
        self.assertEqual(call("qualityTier", lines), 3)

    def test_quality_tier(self):
        word_lines = [{"time": 1, "text": "hello world", "words": [
            {"time": 1, "endTime": 2, "text": "hello"},
            {"time": 2, "endTime": 3, "text": "world"},
        ]}]
        self.assertEqual(call("qualityTier", word_lines), 1)
        line_lines = [{"time": 1, "text": "hello world", "words": []}]
        self.assertEqual(call("qualityTier", line_lines), 2)
        plain_lines = [{"time": -1, "text": "hello world", "words": []}]
        self.assertEqual(call("qualityTier", plain_lines), 3)
        self.assertEqual(call("qualityTier", []), 3)

    def test_parse_yrc(self):
        lines = call("parseYrc", NETEASE_YRC)
        self.assertGreater(len(lines), 0)
        first_header = NETEASE_YRC.splitlines()[0]
        header = re.match(r"^\[(\d+),(\d+)\]", first_header)
        self.assertAlmostEqual(lines[0]["time"], int(header.group(1)) / 1000.0)
        self.assertGreater(len(lines[0]["words"]), 0)
        for line in lines:
            times = [w["time"] for w in line["words"]]
            self.assertEqual(times, sorted(times))
            self.assertEqual(line["text"], "".join(w["text"] for w in line["words"]))
        first_token = re.search(r"\((\d+),(\d+)(?:,\d+)?\)", first_header)
        word = lines[0]["words"][0]
        self.assertAlmostEqual(word["time"], int(first_token.group(1)) / 1000.0)
        self.assertAlmostEqual(word["endTime"] - word["time"], int(first_token.group(2)) / 1000.0)

    def test_parse_yrc_edge(self):
        yrc = (
            "[1000,2000](1000,500,0)Hi(1500,500,0)there\n"
            "(1000,500,0)noheader\n"
            "[2000,3000]\n"
        )
        lines = call("parseYrc", yrc)
        self.assertEqual(len(lines), 1)
        self.assertAlmostEqual(lines[0]["time"], 1.0)
        self.assertEqual(lines[0]["text"], "Hithere")
        self.assertEqual([w["text"] for w in lines[0]["words"]], ["Hi", "there"])
        self.assertAlmostEqual(lines[0]["words"][0]["time"], 1.0)
        self.assertAlmostEqual(lines[0]["words"][0]["endTime"], 1.5)
        self.assertAlmostEqual(lines[0]["words"][1]["time"], 1.5)
        self.assertAlmostEqual(lines[0]["words"][1]["endTime"], 2.0)

    def test_parse_lrc_text(self):
        lrc = (
            "[00:05.42]Hello\n"
            "[00:08.00][00:09.00]Twice\n"
            "[ti:Title]\n"
            "[00:10.00]   \n"
        )
        lines = call("parseLrcText", lrc)
        self.assertEqual(len(lines), 2)
        self.assertAlmostEqual(lines[0]["time"], 5.42)
        self.assertEqual(lines[0]["text"], "Hello")
        self.assertEqual(lines[0]["words"], [])
        self.assertAlmostEqual(lines[1]["time"], 8.0)
        self.assertEqual(lines[1]["text"], "Twice")
        self.assertEqual(lines[1]["words"], [])
        self.assertEqual(call("qualityTier", lines), 2)

    def test_parse_plain_text(self):
        lines = call("parsePlainText", "  first line  \n\nsecond line\n   \n")
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertEqual(line["time"], -1)
            self.assertEqual(line["words"], [])
        self.assertEqual([line["text"] for line in lines], ["first line", "second line"])
        self.assertEqual(call("qualityTier", lines), 3)
        mixed = call("normalizeLines", lines + [{"time": 2, "text": "timed", "words": []}])
        self.assertEqual([line["text"] for line in mixed], ["timed", "first line", "second line"])

    def test_normalize_lines_plain_last(self):
        mixed = [
            {"time": -1, "text": "plain a", "words": []},
            {"time": 3, "text": "timed c", "words": []},
            {"time": -5, "text": "plain b", "words": []},
            {"time": 1, "text": "timed a", "words": []},
            {"time": 2, "text": "timed b", "words": []},
        ]
        lines = call("normalizeLines", mixed)
        self.assertEqual([line["text"] for line in lines], ["timed a", "timed b", "timed c", "plain a", "plain b"])
        self.assertEqual([line["time"] for line in lines], [1, 2, 3, -1, -5])

    def test_quality_tier_new_parsers(self):
        yrc_word = call("parseYrc", "[1000,2000](1000,500,0)hello (1500,500,0)world")
        self.assertEqual(call("qualityTier", yrc_word), 1)
        yrc_char = call("parseYrc", "[1000,2000](1000,500,0)你(1500,500,0)好")
        self.assertEqual(call("qualityTier", yrc_char), 0)
        lrc = call("parseLrcText", "[00:05.42]Hello")
        self.assertEqual(call("qualityTier", lrc), 2)
        plain = call("parsePlainText", "hello\nworld")
        self.assertEqual(call("qualityTier", plain), 3)

    def test_quality_tier_contraction(self):
        lines = [{"time": 1, "text": "I'm so happy", "words": [
            {"time": 1, "endTime": 1.2, "text": "I"},
            {"time": 1.2, "endTime": 1.4, "text": "'m"},
            {"time": 1.4, "endTime": 1.6, "text": "so"},
            {"time": 1.6, "endTime": 2.0, "text": "happy"},
        ]}]
        self.assertEqual(call("qualityTier", lines), 1)

    def test_quality_tier_syllable_split(self):
        lines = [{"time": 1, "text": "Yesterday", "words": [
            {"time": 1, "endTime": 1.3, "text": "Yes"},
            {"time": 1.3, "endTime": 1.6, "text": "ter"},
            {"time": 1.6, "endTime": 2.0, "text": "day"},
        ]}]
        self.assertEqual(call("qualityTier", lines), 0)

    def test_quality_tier_word_tokens(self):
        lines = [{"time": 1, "text": "Yesterday, all my", "words": [
            {"time": 1, "endTime": 1.5, "text": "Yesterday, "},
            {"time": 1.5, "endTime": 1.8, "text": "all "},
            {"time": 1.8, "endTime": 2.0, "text": "my "},
        ]}]
        self.assertEqual(call("qualityTier", lines), 1)

    def test_quality_tier_cjk_per_character(self):
        lines = [{"time": 1, "text": "你好", "words": [
            {"time": 1, "endTime": 1.5, "text": "你"},
            {"time": 1.5, "endTime": 2.0, "text": "好"},
        ]}]
        self.assertEqual(call("qualityTier", lines), 0)

    def test_quality_tier_punctuation_tokens(self):
        lines = [{"time": 1, "text": "We're no strangers to love", "words": [
            {"time": 1, "endTime": 1.2, "text": "We're "},
            {"time": 1.2, "endTime": 1.4, "text": "no "},
            {"time": 1.4, "endTime": 1.6, "text": "strangers "},
            {"time": 1.6, "endTime": 1.8, "text": "to "},
            {"time": 1.8, "endTime": 2.0, "text": "love"},
            {"time": 2.0, "endTime": 2.1, "text": ","},
        ]}]
        self.assertEqual(call("qualityTier", lines), 1)

    def test_quality_tier_punctuation_and_syllables(self):
        lines = [{"time": 1, "text": "Yesterday,", "words": [
            {"time": 1, "endTime": 1.3, "text": "Yes"},
            {"time": 1.3, "endTime": 1.6, "text": "ter"},
            {"time": 1.6, "endTime": 1.9, "text": "day"},
            {"time": 1.9, "endTime": 2.0, "text": ","},
        ]}]
        self.assertEqual(call("qualityTier", lines), 0)

    def test_quality_tier_occasional_split_is_word(self):
        lines = []
        for i in range(5):
            lines.append({"time": i, "text": "hello world", "words": [
                {"time": i, "endTime": i + 0.5, "text": "hello"},
                {"time": i + 0.5, "endTime": i + 1, "text": "world"},
            ]})
        lines.append({"time": 5, "text": "hello world", "words": [
            {"time": 5, "endTime": 5.3, "text": "hel"},
            {"time": 5.3, "endTime": 5.6, "text": "lo"},
            {"time": 5.6, "endTime": 6, "text": "world"},
        ]})
        self.assertEqual(call("qualityTier", lines), 1)

    def test_quality_tier_systematic_syllable_split(self):
        lines = []
        for i in range(6):
            lines.append({"time": i, "text": "Yesterday", "words": [
                {"time": i, "endTime": i + 0.3, "text": "Yes"},
                {"time": i + 0.3, "endTime": i + 0.6, "text": "ter"},
                {"time": i + 0.6, "endTime": i + 1, "text": "day"},
            ]})
        self.assertEqual(call("qualityTier", lines), 0)

    def test_quality_tier_tiny_sample_split(self):
        lines = [
            {"time": 1, "text": "hello", "words": [
                {"time": 1, "endTime": 2, "text": "hello"},
            ]},
            {"time": 2, "text": "hello", "words": [
                {"time": 2, "endTime": 2.5, "text": "hel"},
                {"time": 2.5, "endTime": 3, "text": "lo"},
            ]},
        ]
        self.assertEqual(call("qualityTier", lines), 0)

    def test_parse_timestamp(self):
        self.assertAlmostEqual(call("parseTimestamp", "00:05.42"), 5.42)
        self.assertAlmostEqual(call("parseTimestamp", "1:02.345"), 62.345)
        self.assertAlmostEqual(call("parseTimestamp", "62.345"), 62.345)
        self.assertAlmostEqual(call("parseTimestamp", "1:02:03.400"), 3723.4)
        self.assertIsNone(call("parseTimestamp", "garbage"))

    def test_decode_entities(self):
        self.assertEqual(call("decodeEntities", "&amp; &lt;tag&gt; &#39; &#x41;"), "& <tag> ' A")

    def test_normalize_lines(self):
        ragged = [
            {"time": 5, "text": "b", "words": [{"time": 5, "endTime": 6, "text": "b"}]},
            {"time": -1, "text": "plain"},
            {"time": 1, "text": "a"},
            {"time": 2, "text": "   "},
            {"text": "notime"},
            {"time": 3, "text": "c", "words": [{"text": "c"}]},
        ]
        lines = call("normalizeLines", ragged)
        self.assertEqual([line["text"] for line in lines], ["a", "c", "b", "plain", "notime"])
        self.assertEqual(lines[-1]["time"], -1)
        self.assertEqual(lines[-2]["time"], -1)
        for line in lines:
            self.assertIsInstance(line["time"], (int, float))
            self.assertIsInstance(line["text"], str)
            self.assertIsInstance(line["words"], list)
            for word in line["words"]:
                self.assertIsInstance(word["time"], (int, float))
                self.assertIsInstance(word["endTime"], (int, float))
                self.assertIsInstance(word["text"], str)

    def test_malformed_inputs(self):
        self.assertEqual(call("parseLyricsFileYaml", "not yaml"), [])
        self.assertEqual(call("parseTtml", "not ttml"), [])
        self.assertEqual(call("parseLyricsPlusJson", "{bad json"), [])
        self.assertEqual(call("parseOpenLyricsXml", "not xml"), [])
        self.assertEqual(call("parseLyricsFileYaml", ""), [])
        self.assertEqual(call("parseTtml", ""), [])
        self.assertEqual(call("parseLyricsPlusJson", ""), [])
        self.assertEqual(call("parseOpenLyricsXml", ""), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
