from django.shortcuts import render

from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Result
from .serializers import ResultSerializer,ResultPostSerializer
import requests
from geopy import distance
import os


class ResultView(APIView):
    ''' View for the Result model.
    '''
    types = ['hospitals']

    def get(self, request):
        results = Result.objects.all()
        serializer = ResultSerializer(results, many=True)
        return Response({"results": serializer.data})

    def post(self, request):
        result = request.data.get('result')
        serializer = ResultPostSerializer(data=result)
        if serializer.is_valid(raise_exception=True):
            latitude = serializer.validated_data.get('latitude')
            longitude = serializer.validated_data.get('longitude')
            radius = serializer.validated_data.get('radius')
            gplaces = GPlacesClient.findPlaces(latitude, longitude, radius, self.types)
            distances = GPlacesAdapter.getDistances(latitude,longitude,gplaces)
            minVal = MinImbalanceCalc.getMinimum(distances)
            resultSaved = serializer.save(minimum = minVal)
        return Response({"success": "{}".format(resultSaved.minimum)})


class GPlacesClient():
    ''' Calls the Google Places API
    '''
    def findPlaces(latitude, longitude, radius, types):
        ''' Find places by specified types, around the given coordinate that are radius meters closed.
        '''
        location = '{},{}'.format(latitude, longitude)
        response = requests.get('https://maps.googleapis.com/maps/api/place/search/json?location={}&radius={}&key={}&types={}'.format(location,radius,os.environ.get('GPLACES_KEY'),'||'.join(types)))
        return response.json()


class GPlacesAdapter():
    ''' Parse data obtained by GPlacesClient to the 'format' required by the MinImbalanceCalc.
        i.e: in a list of integers values.
    '''
    def getDistances(latitude, longitude, gplaces):
        distances = []
        originCoord = (latitude, longitude)
        for gplace in gplaces['results']:
            gplaceCoord = (gplace['geometry']['location']['lat'], gplace['geometry']['location']['lng'])
            distances.append(distance.distance(originCoord, gplaceCoord).m)
        return distances


class MinImbalanceCalc():

    def calcImbalance(b,d):
        ''' Calculates imbalance of given distribution. i.e: sum(sum(abs(di-bi)))
        '''
        res = 0
        for di in d:
            for bi in b:
                res+=abs(di-bi)
        if res==0:
            return 1*10**100
        return res

    def getBin(n,l):
        ''' Returns binary number of n with length l. i.e: putting necessary 0's at the begining to achieve the requested length.
        '''
        tmpNum = bin(n)[2:]
        while len(tmpNum) < l:
            tmpNum = '0'+tmpNum
        return tmpNum

    ''' Finds the minimum imbalance for the given distances.
    '''
    def getMinimum(distances):
        ''' Finds minimum imbalance, given the integer distances to medical centers.
        '''
        minVal = 1*10**9
        for i in range(0,2**(len(distances)-1)):
            tmpB = []
            tmpD = []
            num = MinImbalanceCalc.getBin(i,len(distances))
            for j in range(0, len(num)):
                if num[j] == '0':
                    tmpB.append(distances[j])
                else:
                    tmpD.append(distances[j])
            imbalance = MinImbalanceCalc.calcImbalance(tmpB, tmpD)
            minVal = min(minVal, imbalance)
        return minVal


